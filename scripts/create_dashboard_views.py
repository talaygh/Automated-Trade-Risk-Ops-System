import os
from sqlalchemy import text
from db_connection import get_engine


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SQL_PATH = os.path.join(BASE_DIR, "sql", "06_create_dashboard_views.sql")


def create_dashboard_views():
    engine = get_engine()

    if not os.path.exists(SQL_PATH):
        raise FileNotFoundError(f"Missing SQL file: {SQL_PATH}")

    with open(SQL_PATH, "r") as file:
        sql_script = file.read()

    statements = [
        statement.strip()
        for statement in sql_script.split(";")
        if statement.strip()
    ]

    with engine.begin() as conn:
        for statement in statements:
            conn.execute(text(statement))

    print("Dashboard SQL views created successfully.")


if __name__ == "__main__":
    create_dashboard_views()