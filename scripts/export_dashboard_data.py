import os
import pandas as pd
from db_connection import get_engine


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DASHBOARD_DIR = os.path.join(BASE_DIR, "dashboard")

DASHBOARD_VIEWS = [
    "vw_executive_kpis",
    "vw_position_risk_summary",
    "vw_sector_exposure_summary",
    "vw_risk_exceptions_summary",
    "vw_risk_exception_counts",
    "vw_risk_exceptions_by_symbol",
    "vw_broker_reconciliation_summary",
    "vw_reconciliation_counts",
    "vw_trade_activity_summary",
    "vw_audit_log_summary",
    "vw_audit_status_counts"
]


def export_dashboard_views():
    engine = get_engine()

    os.makedirs(DASHBOARD_DIR, exist_ok=True)

    for view_name in DASHBOARD_VIEWS:
        query = f"SELECT * FROM {view_name};"
        output_path = os.path.join(DASHBOARD_DIR, f"{view_name}.csv")

        df = pd.read_sql(query, engine)
        df.to_csv(output_path, index=False)

        print(f"Exported {view_name}: {len(df):,} rows -> {output_path}")

    print("\nDashboard data export completed successfully.")


if __name__ == "__main__":
    export_dashboard_views()