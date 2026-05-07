import os
import pandas as pd
from sqlalchemy import text
from db_connection import get_engine

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")


def clear_existing_data(engine):
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM reconciliation_breaks;"))
        conn.execute(text("DELETE FROM risk_exceptions;"))
        conn.execute(text("DELETE FROM positions;"))
        conn.execute(text("DELETE FROM broker_trades;"))
        conn.execute(text("DELETE FROM raw_trades;"))

    print("Cleared old trade, position, risk, and reconciliation data.")


def load_csv_to_mysql(engine, file_name, table_name):
    file_path = os.path.join(DATA_DIR, file_name)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Missing file: {file_path}")

    df = pd.read_csv(file_path)

    df.to_sql(
        name=table_name,
        con=engine,
        if_exists="append",
        index=False
    )

    print(f"Loaded {len(df)} rows into {table_name}")


def main():
    engine = get_engine()

    clear_existing_data(engine)

    load_csv_to_mysql(engine, "internal_trades.csv", "raw_trades")
    load_csv_to_mysql(engine, "broker_trades.csv", "broker_trades")

    print("Data load complete.")


if __name__ == "__main__":
    main()