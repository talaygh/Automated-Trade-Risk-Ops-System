import pandas as pd
from sqlalchemy import text
from db_connection import get_engine


def get_break_status(severity):
    if severity == "CRITICAL":
        return "ESCALATED"
    elif severity == "HIGH":
        return "OPEN"
    elif severity == "MEDIUM":
        return "IN_REVIEW"
    else:
        return "RESOLVED"


def add_break(breaks, trade_id, break_type, internal_value, broker_value, severity):
    breaks.append({
        "trade_id": trade_id,
        "break_type": break_type,
        "internal_value": str(internal_value),
        "broker_value": str(broker_value),
        "severity": severity,
        "status": get_break_status(severity)
    })


def run_reconciliation():
    engine = get_engine()

    internal = pd.read_sql("SELECT * FROM raw_trades;", engine)
    broker = pd.read_sql("SELECT * FROM broker_trades;", engine)

    breaks = []

    # ------------------------------------------------------------
    # 1. Detect duplicate broker trade IDs / duplicate trade IDs
    # ------------------------------------------------------------
    duplicate_broker_trades = (
        broker[broker.duplicated(subset=["trade_id"], keep=False)]
        .sort_values("trade_id")
    )

    for trade_id in duplicate_broker_trades["trade_id"].drop_duplicates():
        add_break(
            breaks=breaks,
            trade_id=trade_id,
            break_type="DUPLICATE_BROKER_TRADE",
            internal_value="Expected 1 broker record",
            broker_value="Multiple broker records",
            severity="HIGH"
        )

    # Use first broker record for field-by-field matching after duplicate check
    broker_deduped = broker.drop_duplicates(subset=["trade_id"], keep="first")

    # ------------------------------------------------------------
    # 2. Detect missing broker trades
    # ------------------------------------------------------------
    merged = internal.merge(
        broker_deduped,
        on="trade_id",
        how="left",
        suffixes=("_internal", "_broker")
    )

    for _, row in merged.iterrows():
        trade_id = row["trade_id"]

        if pd.isna(row["broker_trade_id"]):
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="MISSING_BROKER_TRADE",
                internal_value="Trade exists internally",
                broker_value="Missing from broker file",
                severity="CRITICAL"
            )
            continue

        # Quantity mismatch
        if row["quantity_internal"] != row["quantity_broker"]:
            severity = "HIGH" if abs(row["quantity_internal"] - row["quantity_broker"]) >= 200 else "MEDIUM"
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="QUANTITY_MISMATCH",
                internal_value=row["quantity_internal"],
                broker_value=row["quantity_broker"],
                severity=severity
            )

        # Price mismatch
        price_internal = round(float(row["price_internal"]), 4)
        price_broker = round(float(row["price_broker"]), 4)

        if price_internal != price_broker:
            price_diff_pct = abs(price_internal - price_broker) / price_internal if price_internal else 0
            severity = "HIGH" if price_diff_pct >= 0.05 else "MEDIUM"

            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="PRICE_MISMATCH",
                internal_value=price_internal,
                broker_value=price_broker,
                severity=severity
            )

        # Notional mismatch
        notional_internal = round(float(row["notional_internal"]), 2)
        notional_broker = round(float(row["notional_broker"]), 2)

        if notional_internal != notional_broker:
            notional_diff = abs(notional_internal - notional_broker)
            severity = "HIGH" if notional_diff >= 50_000 else "MEDIUM"

            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="NOTIONAL_MISMATCH",
                internal_value=notional_internal,
                broker_value=notional_broker,
                severity=severity
            )

        # Side mismatch
        if row["side_internal"] != row["side_broker"]:
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="SIDE_MISMATCH",
                internal_value=row["side_internal"],
                broker_value=row["side_broker"],
                severity="HIGH"
            )

        # Account mismatch
        if row["account_internal"] != row["account_broker"]:
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="ACCOUNT_MISMATCH",
                internal_value=row["account_internal"],
                broker_value=row["account_broker"],
                severity="MEDIUM"
            )

        # Counterparty mismatch
        if row["counterparty_internal"] != row["counterparty_broker"]:
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="COUNTERPARTY_MISMATCH",
                internal_value=row["counterparty_internal"],
                broker_value=row["counterparty_broker"],
                severity="MEDIUM"
            )

        # Trade status mismatch
        if row["trade_status_internal"] != row["trade_status_broker"]:
            add_break(
                breaks=breaks,
                trade_id=trade_id,
                break_type="TRADE_STATUS_MISMATCH",
                internal_value=row["trade_status_internal"],
                broker_value=row["trade_status_broker"],
                severity="LOW"
            )

    # ------------------------------------------------------------
    # 3. Detect broker records missing from internal system
    # ------------------------------------------------------------
    broker_only = broker_deduped.merge(
        internal[["trade_id"]],
        on="trade_id",
        how="left",
        indicator=True
    )

    broker_only = broker_only[broker_only["_merge"] == "left_only"]

    for _, row in broker_only.iterrows():
        add_break(
            breaks=breaks,
            trade_id=row["trade_id"],
            break_type="MISSING_INTERNAL_TRADE",
            internal_value="Missing from internal file",
            broker_value="Trade exists in broker file",
            severity="CRITICAL"
        )

    # ------------------------------------------------------------
    # 4. Clear old breaks and reload
    # ------------------------------------------------------------
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM reconciliation_breaks;"))

    if breaks:
        breaks_df = pd.DataFrame(breaks)

        breaks_df.to_sql(
            name="reconciliation_breaks",
            con=engine,
            if_exists="append",
            index=False
        )

        print(f"Loaded {len(breaks_df)} reconciliation breaks.")

        print("\nBreak count by type:")
        print(breaks_df["break_type"].value_counts())

        print("\nBreak count by severity:")
        print(breaks_df["severity"].value_counts())

    else:
        print("No reconciliation breaks found.")


if __name__ == "__main__":
    run_reconciliation()