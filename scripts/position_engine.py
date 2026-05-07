import pandas as pd
import yfinance as yf
from sqlalchemy import text
from db_connection import get_engine


def get_latest_prices(symbols):
    prices = {}

    for symbol in symbols:
        try:
            ticker = yf.Ticker(symbol)
            history = ticker.history(period="5d")

            if not history.empty:
                latest_price = float(history["Close"].iloc[-1])
                prices[symbol] = round(latest_price, 4)
            else:
                prices[symbol] = None

        except Exception:
            prices[symbol] = None

    return prices


def calculate_positions():
    engine = get_engine()

    query = """
        SELECT
            symbol,
            sector,
            asset_class,
            side,
            quantity,
            price,
            notional,
            trade_status
        FROM raw_trades
        WHERE trade_status IN ('BOOKED', 'AMENDED');
    """

    trades = pd.read_sql(query, engine)

    trades["signed_quantity"] = trades.apply(
        lambda row: row["quantity"] if row["side"] == "BUY" else -row["quantity"],
        axis=1
    )

    positions = trades.groupby(["symbol", "sector", "asset_class"]).agg(
        net_quantity=("signed_quantity", "sum"),
        total_abs_notional=("notional", "sum"),
        total_quantity=("quantity", "sum")
    ).reset_index()

    positions["avg_price"] = (
        positions["total_abs_notional"] / positions["total_quantity"]
    ).round(4)

    symbols = positions["symbol"].tolist()
    latest_prices = get_latest_prices(symbols)

    positions["market_price"] = positions.apply(
        lambda row: latest_prices.get(row["symbol"])
        if latest_prices.get(row["symbol"]) is not None
        else row["avg_price"],
        axis=1
    )

    positions["market_value"] = (
        positions["net_quantity"] * positions["market_price"]
    ).round(2)

    positions["unrealized_pnl"] = (
        (positions["market_price"] - positions["avg_price"])
        * positions["net_quantity"]
    ).round(2)

    positions["as_of_date"] = pd.Timestamp.today().date()

    final_positions = positions[
        [
            "as_of_date",
            "symbol",
            "sector",
            "asset_class",
            "net_quantity",
            "avg_price",
            "market_price",
            "market_value",
            "unrealized_pnl"
        ]
    ]

    with engine.begin() as conn:
        conn.execute(text("DELETE FROM positions;"))

    final_positions.to_sql(
        name="positions",
        con=engine,
        if_exists="append",
        index=False
    )

    print(f"Calculated and loaded {len(final_positions)} live-priced positions.")
    print(final_positions)


if __name__ == "__main__":
    calculate_positions()