import os
import pandas as pd
from db_connection import get_engine


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORTS_DIR = os.path.join(BASE_DIR, "reports")

os.makedirs(REPORTS_DIR, exist_ok=True)


def generate_daily_report():
    engine = get_engine()

    trades = pd.read_sql("SELECT * FROM raw_trades;", engine)
    broker_trades = pd.read_sql("SELECT * FROM broker_trades;", engine)
    positions = pd.read_sql("SELECT * FROM positions;", engine)
    risk_exceptions = pd.read_sql("SELECT * FROM risk_exceptions;", engine)
    recon_breaks = pd.read_sql("SELECT * FROM reconciliation_breaks;", engine)
    audit_log = pd.read_sql("SELECT * FROM audit_log;", engine)

    report_path = os.path.join(REPORTS_DIR, "daily_trade_risk_ops_report.xlsx")

    open_risk_exceptions = risk_exceptions[
        risk_exceptions["status"].isin(["OPEN", "IN_REVIEW", "ESCALATED"])
    ]

    open_recon_breaks = recon_breaks[
        recon_breaks["status"].isin(["OPEN", "IN_REVIEW", "ESCALATED"])
    ]

    executive_summary = pd.DataFrame({
        "Metric": [
            "Internal Trades Loaded",
            "Broker Trades Loaded",
            "Positions Calculated",
            "Symbols Traded",
            "Sectors Covered",
            "Total Market Value",
            "Total Unrealized P&L",
            "Open Risk Exceptions",
            "Open Reconciliation Breaks",
            "Critical Risk Exceptions",
            "Critical Reconciliation Breaks"
        ],
        "Value": [
            len(trades),
            len(broker_trades),
            len(positions),
            trades["symbol"].nunique(),
            trades["sector"].nunique(),
            round(positions["market_value"].sum(), 2),
            round(positions["unrealized_pnl"].sum(), 2),
            len(open_risk_exceptions),
            len(open_recon_breaks),
            len(risk_exceptions[risk_exceptions["severity"] == "CRITICAL"]),
            len(recon_breaks[recon_breaks["severity"] == "CRITICAL"])
        ]
    })

    trade_summary_by_sector = (
        trades.groupby("sector")
        .agg(
            trade_count=("trade_id", "count"),
            total_notional=("notional", "sum"),
            avg_notional=("notional", "mean"),
            unique_symbols=("symbol", "nunique")
        )
        .reset_index()
        .sort_values("total_notional", ascending=False)
    )

    trade_summary_by_status = (
        trades.groupby("trade_status")
        .agg(
            trade_count=("trade_id", "count"),
            total_notional=("notional", "sum")
        )
        .reset_index()
        .sort_values("trade_count", ascending=False)
    )

    position_summary_by_sector = (
        positions.groupby("sector")
        .agg(
            position_count=("symbol", "count"),
            total_market_value=("market_value", "sum"),
            total_unrealized_pnl=("unrealized_pnl", "sum")
        )
        .reset_index()
        .sort_values("total_market_value", ascending=False)
    )

    risk_summary = (
        risk_exceptions.groupby(["severity", "exception_type", "status", "owner"])
        .size()
        .reset_index(name="exception_count")
        .sort_values("exception_count", ascending=False)
    )

    recon_summary = (
        recon_breaks.groupby(["severity", "break_type", "status"])
        .size()
        .reset_index(name="break_count")
        .sort_values("break_count", ascending=False)
    )

    top_market_value_positions = (
        positions.assign(abs_market_value=positions["market_value"].abs())
        .sort_values("abs_market_value", ascending=False)
        .head(20)
        .drop(columns=["abs_market_value"])
    )

    top_unrealized_losses = (
        positions.sort_values("unrealized_pnl", ascending=True)
        .head(20)
    )

    top_risk_exceptions = (
        risk_exceptions.sort_values(
            by=["severity", "actual_value"],
            ascending=[True, False]
        )
        .head(100)
    )

    top_recon_breaks = (
        recon_breaks.sort_values(
            by=["severity", "created_at"],
            ascending=[True, False]
        )
        .head(100)
    )

    with pd.ExcelWriter(report_path, engine="openpyxl") as writer:
        executive_summary.to_excel(writer, sheet_name="Executive Summary", index=False)
        trade_summary_by_sector.to_excel(writer, sheet_name="Trades by Sector", index=False)
        trade_summary_by_status.to_excel(writer, sheet_name="Trades by Status", index=False)
        position_summary_by_sector.to_excel(writer, sheet_name="Positions by Sector", index=False)
        risk_summary.to_excel(writer, sheet_name="Risk Summary", index=False)
        recon_summary.to_excel(writer, sheet_name="Recon Summary", index=False)
        top_market_value_positions.to_excel(writer, sheet_name="Top Exposures", index=False)
        top_unrealized_losses.to_excel(writer, sheet_name="Top Losses", index=False)
        top_risk_exceptions.to_excel(writer, sheet_name="Risk Detail Sample", index=False)
        top_recon_breaks.to_excel(writer, sheet_name="Recon Detail Sample", index=False)
        audit_log.to_excel(writer, sheet_name="Audit Log", index=False)

    print(f"Daily report generated: {report_path}")


if __name__ == "__main__":
    generate_daily_report()