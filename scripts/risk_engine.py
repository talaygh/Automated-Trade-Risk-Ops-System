import json
import os
import pandas as pd
from sqlalchemy import text
from db_connection import get_engine


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "risk_limits.json")


def load_risk_config():
    with open(CONFIG_PATH, "r") as file:
        return json.load(file)


def get_threshold_severity(actual_value, limit_value):
    """
    Severity based on how far actual value is beyond the limit.
    """
    if limit_value == 0:
        return "HIGH"

    ratio = abs(float(actual_value)) / abs(float(limit_value))

    if ratio >= 1.50:
        return "CRITICAL"
    elif ratio >= 1.20:
        return "HIGH"
    elif ratio >= 1.00:
        return "MEDIUM"
    else:
        return "LOW"


def get_status_from_severity(severity):
    """
    Simulate realistic exception workflow status.
    """
    if severity == "CRITICAL":
        return "ESCALATED"
    elif severity == "HIGH":
        return "OPEN"
    elif severity == "MEDIUM":
        return "IN_REVIEW"
    else:
        return "RESOLVED"


def add_exception(
    exceptions,
    exception_date,
    symbol,
    exception_type,
    severity,
    actual_value,
    limit_value,
    owner
):
    exceptions.append({
        "exception_date": exception_date,
        "symbol": symbol,
        "exception_type": exception_type,
        "severity": severity,
        "actual_value": round(float(actual_value), 2),
        "limit_value": round(float(limit_value), 2),
        "status": get_status_from_severity(severity),
        "owner": owner
    })


def run_risk_checks():
    engine = get_engine()
    config = load_risk_config()

    position_limits = config["position_limits"]
    trade_notional_limit = float(config["trade_notional_limit"])
    warning_pct = float(config["warning_threshold_pct"])

    position_loss_warning_limit = float(config["position_loss_warning_limit"])
    position_loss_breach_limit = float(config["position_loss_breach_limit"])
    concentration_limit_pct = float(config["concentration_limit_pct"])
    price_variance_warning_pct = float(config["price_variance_warning_pct"])
    price_variance_breach_pct = float(config["price_variance_breach_pct"])

    max_trade_exceptions = int(config["max_trade_exceptions"])
    max_price_variance_exceptions = int(config["max_price_variance_exceptions"])
    max_data_quality_exceptions = int(config["max_data_quality_exceptions"])

    today = pd.Timestamp.today().date()
    exceptions = []

    positions = pd.read_sql("SELECT * FROM positions;", engine)
    trades = pd.read_sql("SELECT * FROM raw_trades;", engine)

    active_trades = trades[trades["trade_status"].isin(["BOOKED", "AMENDED"])].copy()

    # ------------------------------------------------------------
    # 1. Position exposure checks
    # ------------------------------------------------------------
    for _, row in positions.iterrows():
        symbol = row["symbol"]
        market_value = abs(float(row["market_value"]))

        if symbol in position_limits:
            limit_value = float(position_limits[symbol])
            warning_value = limit_value * warning_pct

            if market_value >= limit_value:
                severity = get_threshold_severity(market_value, limit_value)

                add_exception(
                    exceptions=exceptions,
                    exception_date=today,
                    symbol=symbol,
                    exception_type="POSITION_LIMIT_BREACH",
                    severity=severity,
                    actual_value=market_value,
                    limit_value=limit_value,
                    owner="Risk Manager"
                )

            elif market_value >= warning_value:
                add_exception(
                    exceptions=exceptions,
                    exception_date=today,
                    symbol=symbol,
                    exception_type="POSITION_LIMIT_WARNING",
                    severity="LOW",
                    actual_value=market_value,
                    limit_value=limit_value,
                    owner="Risk Manager"
                )

    # ------------------------------------------------------------
    # 2. Concentration risk checks
    # ------------------------------------------------------------
    total_abs_market_value = positions["market_value"].abs().sum()

    if total_abs_market_value > 0:
        positions["portfolio_weight"] = positions["market_value"].abs() / total_abs_market_value

        concentration_positions = positions[
            positions["portfolio_weight"] >= concentration_limit_pct
        ].copy()

        for _, row in concentration_positions.iterrows():
            severity = get_threshold_severity(
                actual_value=float(row["portfolio_weight"]),
                limit_value=concentration_limit_pct
            )

            add_exception(
                exceptions=exceptions,
                exception_date=today,
                symbol=row["symbol"],
                exception_type="CONCENTRATION_RISK",
                severity=severity,
                actual_value=float(row["portfolio_weight"]),
                limit_value=concentration_limit_pct,
                owner="Portfolio Risk"
            )

    # ------------------------------------------------------------
    # 3. Unrealized P&L loss checks
    # ------------------------------------------------------------
    for _, row in positions.iterrows():
        symbol = row["symbol"]
        unrealized_pnl = float(row["unrealized_pnl"])
        loss_amount = abs(unrealized_pnl)

        if unrealized_pnl <= -position_loss_breach_limit:
            severity = get_threshold_severity(loss_amount, position_loss_breach_limit)

            add_exception(
                exceptions=exceptions,
                exception_date=today,
                symbol=symbol,
                exception_type="UNREALIZED_LOSS_BREACH",
                severity=severity,
                actual_value=loss_amount,
                limit_value=position_loss_breach_limit,
                owner="Portfolio Risk"
            )

        elif unrealized_pnl <= -position_loss_warning_limit:
            add_exception(
                exceptions=exceptions,
                exception_date=today,
                symbol=symbol,
                exception_type="UNREALIZED_LOSS_WARNING",
                severity="MEDIUM",
                actual_value=loss_amount,
                limit_value=position_loss_warning_limit,
                owner="Portfolio Risk"
            )

    # ------------------------------------------------------------
    # 4. Large trade notional checks
    # ------------------------------------------------------------
    trade_warning_limit = trade_notional_limit * warning_pct

    large_trade_candidates = active_trades[
        active_trades["notional"] >= trade_warning_limit
    ].copy()

    large_trade_candidates = large_trade_candidates.sort_values(
        by="notional",
        ascending=False
    ).head(max_trade_exceptions)

    for _, row in large_trade_candidates.iterrows():
        notional = float(row["notional"])

        if notional >= trade_notional_limit:
            exception_type = "LARGE_TRADE_BREACH"
            severity = get_threshold_severity(notional, trade_notional_limit)
        else:
            exception_type = "LARGE_TRADE_WARNING"
            severity = "LOW"

        add_exception(
            exceptions=exceptions,
            exception_date=today,
            symbol=row["symbol"],
            exception_type=exception_type,
            severity=severity,
            actual_value=notional,
            limit_value=trade_notional_limit,
            owner="Trade Ops"
        )

    # ------------------------------------------------------------
    # 5. Unusual trade price variance checks
    # ------------------------------------------------------------
    symbol_avg_price = (
        active_trades.groupby("symbol")["price"]
        .mean()
        .rename("symbol_avg_price")
        .reset_index()
    )

    price_check = active_trades.merge(symbol_avg_price, on="symbol", how="left")
    price_check["price_variance_pct"] = (
        (price_check["price"] - price_check["symbol_avg_price"]).abs()
        / price_check["symbol_avg_price"]
    )

    variance_candidates = price_check[
        price_check["price_variance_pct"] >= price_variance_warning_pct
    ].copy()

    variance_candidates = variance_candidates.sort_values(
        by="price_variance_pct",
        ascending=False
    ).head(max_price_variance_exceptions)

    for _, row in variance_candidates.iterrows():
        variance_pct = float(row["price_variance_pct"])

        if variance_pct >= price_variance_breach_pct:
            exception_type = "PRICE_VARIANCE_BREACH"
            severity = get_threshold_severity(variance_pct, price_variance_breach_pct)
            limit_value = price_variance_breach_pct
        else:
            exception_type = "PRICE_VARIANCE_WARNING"
            severity = "LOW"
            limit_value = price_variance_warning_pct

        add_exception(
            exceptions=exceptions,
            exception_date=today,
            symbol=row["symbol"],
            exception_type=exception_type,
            severity=severity,
            actual_value=variance_pct,
            limit_value=limit_value,
            owner="Market Data Ops"
        )

    # ------------------------------------------------------------
    # 6. Data quality checks
    # ------------------------------------------------------------
    data_quality_breaks = []

    invalid_price_trades = trades[
        (trades["price"].isna()) | (trades["price"] <= 0)
    ].copy()

    for _, row in invalid_price_trades.head(max_data_quality_exceptions).iterrows():
        data_quality_breaks.append({
            "symbol": row["symbol"],
            "exception_type": "INVALID_TRADE_PRICE",
            "severity": "CRITICAL",
            "actual_value": row["price"] if pd.notna(row["price"]) else 0,
            "limit_value": 0.01,
            "owner": "Data Quality"
        })

    invalid_status_trades = trades[
        ~trades["trade_status"].isin(["BOOKED", "AMENDED", "PENDING", "CANCELLED"])
    ].copy()

    remaining_capacity = max_data_quality_exceptions - len(data_quality_breaks)

    for _, row in invalid_status_trades.head(max(remaining_capacity, 0)).iterrows():
        data_quality_breaks.append({
            "symbol": row["symbol"],
            "exception_type": "INVALID_TRADE_STATUS",
            "severity": "MEDIUM",
            "actual_value": 1,
            "limit_value": 0,
            "owner": "Data Quality"
        })

    for item in data_quality_breaks:
        add_exception(
            exceptions=exceptions,
            exception_date=today,
            symbol=item["symbol"],
            exception_type=item["exception_type"],
            severity=item["severity"],
            actual_value=item["actual_value"],
            limit_value=item["limit_value"],
            owner=item["owner"]
        )

    # ------------------------------------------------------------
    # 7. Reload risk exceptions table
    # ------------------------------------------------------------
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM risk_exceptions;"))

    if exceptions:
        exceptions_df = pd.DataFrame(exceptions)

        exceptions_df.to_sql(
            name="risk_exceptions",
            con=engine,
            if_exists="append",
            index=False
        )

        print(f"Loaded {len(exceptions_df):,} risk exceptions.")

        print("\nException count by type:")
        print(exceptions_df["exception_type"].value_counts())

        print("\nException count by severity:")
        print(exceptions_df["severity"].value_counts())

        print("\nException count by owner:")
        print(exceptions_df["owner"].value_counts())

    else:
        print("No risk exceptions found.")


if __name__ == "__main__":
    run_risk_checks()