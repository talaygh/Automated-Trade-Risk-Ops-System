# Automated Trade Risk Ops System

> An automated Python + MySQL trade operations system for ingesting trades, maintaining positions, monitoring risk limits, reconciling broker records, logging pipeline activity, and powering a Tableau dashboard.

**Author:** Talay Kamali · Data Analyst  
**Stack:** Python · MySQL · Pandas · SQLAlchemy · PyMySQL · yfinance · openpyxl · Tableau  
**Data:** Synthetic institutional-style equity trade and broker records — 250,000 internal trades and 249,999 broker confirmations  
**Dashboard:** Tableau packaged workbook in `dashboard/Automated_Trade_Risk_Ops_Dashboard.twbx`

---

## TL;DR

I built an automated trade risk operations platform that simulates the kind of Python/MySQL system a lean trading operations team would use to reduce manual checks, monitor exposure, and surface trade breaks.

The system generates 250,000 internal trades, creates broker-side confirmation data with intentional breaks, loads everything into MySQL, calculates positions using latest market prices, applies risk controls, reconciles internal records against broker files, logs every pipeline step, generates an Excel report, exports dashboard-ready datasets, and supports a 6-page Tableau workbook.

This is not a forecasting project and not a pure dashboard project. It is an end-to-end operational automation project built around the trade lifecycle:

trade files → database → position engine → risk controls → reconciliation → audit log → reporting layer → Tableau dashboard

The goal was to show practical ownership of the exact work described in a technical Risk / Trade Operations role: building Python systems, working with MySQL, keeping positions accurate, reporting risk issues, communicating broker breaks, and replacing manual checks with repeatable automation.

---

## The story behind it

Trade operations work is full of small manual checks that become risky at scale.

A trade file lands. A broker confirmation file arrives separately. Positions need to be updated. Large exposures need to be reviewed. Risk exceptions need to be surfaced. Broker breaks need to be investigated. Management needs a daily view of what happened, what failed, and what still needs attention.

In a small trading firm, this work cannot rely on a large support team or slow manual spreadsheets. The system has to be simple, traceable, and automated.

This project recreates that workflow in a controlled local environment. It does not connect to a real broker or real trading system, because that data is not publicly available. Instead, it uses realistic synthetic trade and broker records, then applies the same type of checks a trade ops analyst would own in production.

The emphasis is on operational reliability:

- Can the data be loaded cleanly?
- Are positions calculated consistently?
- Are risk limits applied from configurable rules?
- Are broker differences detected?
- Are failures logged?
- Can the system be rerun end-to-end with one command?
- Can the results be monitored by a non-technical stakeholder?

---

## Project structure

```text
Automated Trade Risk Ops System/
├── config/
│   └── risk_limits.json                  # Config-driven risk thresholds
├── data/                                 # Generated trade/broker CSVs (gitignored)
├── dashboard/
│   ├── Automated_Trade_Risk_Ops_Dashboard.twb
│   ├── Automated_Trade_Risk_Ops_Dashboard.twbx
│   └── screenshots/                      # Dashboard screenshots for README
├── logs/                                 # Runtime logs if enabled
├── outputs/                              # Dashboard CSV exports (gitignored)
├── reports/                              # Excel daily report output (gitignored)
├── scripts/
│   ├── audit_logger.py                   # Writes process status to MySQL audit table
│   ├── create_dashboard_views.py         # Recreates SQL views for dashboarding
│   ├── create_sample_data.py             # Generates internal and broker trade files
│   ├── db_connection.py                  # MySQL connection via .env credentials
│   ├── export_dashboard_data.py          # Exports dashboard-ready CSVs
│   ├── load_data.py                      # Loads trade and broker CSVs into MySQL
│   ├── position_engine.py                # Calculates positions, exposure, and P&L
│   ├── reconciliation_engine.py          # Detects broker/internal trade breaks
│   ├── report_generator.py               # Builds Excel daily operations report
│   └── risk_engine.py                    # Applies risk and data quality controls
├── sql/
│   ├── 01_create_tables.sql              # MySQL schema
│   ├── 02_verify_counts.sql              # Row-count verification queries
│   ├── 03_risk_exception_checks.sql      # Risk exception validation queries
│   ├── 04_reconciliation_checks.sql      # Broker break validation queries
│   ├── 05_position_checks.sql            # Position validation queries
│   └── 06_create_dashboard_views.sql     # Dashboard SQL views
├── .env.example                          # Safe credential template
├── .gitignore
├── main.py                               # One-command end-to-end pipeline
├── README.md
└── requirements.txt
```

---

## System workflow

The full pipeline runs from `main.py`.

```text
1. Generate internal trade records and broker confirmations
2. Load files into MySQL
3. Calculate net positions, market value, and unrealized P&L
4. Apply risk controls and create open exceptions
5. Reconcile internal trades against broker records
6. Log every process step to the audit table
7. Generate Excel operations report
8. Recreate dashboard SQL views
9. Export dashboard-ready CSVs for Tableau
```

The pipeline can be rerun safely. Before each run, old generated records are cleared from the operational tables so the database does not accumulate duplicate trade IDs.

---

## Tableau dashboard

The Tableau workbook contains 6 pages:

1. **Executive Overview** — KPI cards, market value, P&L, exposure by sector, and risk summary
2. **Risk Exceptions** — exception type, severity, owner, and detail-level exception table
3. **Broker Reconciliation** — broker break type, severity, status, and detailed break records
4. **Operations Audit** — pipeline success/failure monitoring and process audit trail
5. **Trading Activity** — trade notional by sector, broker, counterparty, and trade status
6. **Methodology & Insights** — business purpose, pipeline methodology, risk controls, reconciliation controls, and key insights

### Dashboard previews

![Executive Overview](dashboard/screenshots/01_executive_overview.png)

![Risk Exceptions](dashboard/screenshots/02_risk_exceptions.png)

The dashboard is intentionally built as an operations monitoring tool, not as a decorative BI report. The pages answer practical questions:

- What is the current exposure?
- Where are the largest risk exceptions?
- Which broker breaks are still open?
- Did the pipeline run successfully?
- Which sectors, brokers, and counterparties are driving activity?
- What controls are built into the system?

---

## Key controls built

### Position and exposure controls

The position engine calculates net quantity, average price, latest market price, market value, and unrealized P&L by symbol. Latest market prices are pulled through `yfinance`, with fallback logic so the pipeline can still complete if a price call fails.

### Risk controls

The risk engine applies multiple checks, including:

- Position limit breaches
- Position warning thresholds
- Concentration risk
- Unrealized loss checks
- Large trade notional checks
- Price variance checks
- Data quality exceptions

Risk thresholds are stored in `config/risk_limits.json`, not hardcoded into the engine. This makes the project closer to a real control framework, where business users can adjust limits without rewriting Python logic.

### Broker reconciliation controls

The reconciliation engine compares internal trades against broker confirmations and flags:

- Missing broker trades
- Duplicate broker trades
- Quantity mismatches
- Price mismatches
- Notional mismatches
- Side mismatches
- Account mismatches
- Counterparty mismatches
- Trade status mismatches

Each break is stored in MySQL with status and severity so it can be reviewed in reports and dashboards.

### Audit controls

Every major pipeline step writes to the `audit_log` table. This makes the workflow traceable and helps answer whether a process completed successfully, failed, or needs review.

---

## Key outputs

The project produces several operational outputs:

- MySQL tables for raw trades, broker trades, positions, risk exceptions, reconciliation breaks, and audit logs
- SQL views for dashboard-ready reporting
- Excel daily operations report in `reports/`
- CSV exports for Tableau in `outputs/`
- Tableau workbook in `dashboard/`
- Repeatable command-line pipeline through `main.py`

---

## Methodology highlights

What separates this from a basic CSV-to-dashboard project:

1. **End-to-end automation** — the full workflow runs from one command instead of separate manual steps
2. **Database-backed design** — MySQL stores raw, processed, exception, reconciliation, and audit data
3. **Config-driven risk logic** — limits live in a JSON config file instead of being buried in Python code
4. **Broker-style reconciliation** — internal and external trade files are compared like a real operations break process
5. **Latest market pricing** — position market value and unrealized P&L use latest available market prices
6. **Audit logging** — each process step writes status records to MySQL
7. **Dashboard-ready views and exports** — the reporting layer is separated from raw operational tables
8. **Executive reporting** — the Excel report includes summary, risk, reconciliation, exposure, loss, and audit sections
9. **GitHub-safe credential handling** — real database credentials are stored in `.env`, not committed to source control

---

## Limitations and honest caveats

- **Synthetic trades, not live broker data** — real trade and broker files are not public, so the project uses realistic generated data to demonstrate the workflow
- **Local MySQL database** — the system runs locally rather than on a cloud database or production scheduler
- **Yahoo Finance prices are used for market data** — good enough for portfolio demonstration, but production systems would use licensed market data
- **No real order management system integration** — this project focuses on trade operations logic, not OMS/EMS connectivity
- **No automated email alerting yet** — exceptions are written to MySQL, Excel, and Tableau, but a future version could send email or Slack alerts
- **No Docker/Airflow deployment** — intentionally skipped to keep the project focused on the JD: Python, MySQL, risk operations, and automation

---

## Reproducibility

### 1. Clone the repo

```bash
git clone https://github.com/talaygh/Automated-Trade-Risk-Ops-System.git
cd Automated-Trade-Risk-Ops-System
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Create local environment file

```bash
cp .env.example .env
```

Update `.env` with your local MySQL credentials:

```env
DB_USER=root
DB_PASSWORD=your_mysql_password_here
DB_HOST=127.0.0.1
DB_PORT=3306
DB_NAME=trade_ops
```

### 4. Create the MySQL schema

Open MySQL Workbench and run:

```text
sql/01_create_tables.sql
```

This creates the `trade_ops` database and all required tables.

### 5. Run the full pipeline

```bash
python3 main.py
```

The pipeline will generate data, load MySQL tables, calculate positions, run risk checks, run reconciliation, write audit logs, generate reports, recreate dashboard views, and export dashboard data.

### 6. Open the Tableau dashboard

Open:

```text
dashboard/Automated_Trade_Risk_Ops_Dashboard.twbx
```

The packaged workbook is included so the dashboard can be reviewed without rebuilding every sheet from scratch.

---

## Business impact

This project demonstrates how manual trade operations checks can be turned into a repeatable control process.

Instead of reviewing trade files, broker confirmations, exposure calculations, and exception lists separately, the system centralizes them into a single automated workflow. That reduces manual effort, improves traceability, and gives risk and operations users a cleaner view of what needs attention.

In a real trading operations environment, this type of system could support:

- faster daily trade validation
- better position accuracy
- earlier risk breach detection
- cleaner broker break management
- stronger auditability
- more reliable executive reporting

---

## Connect

[LinkedIn](https://www.linkedin.com/in/talaykamali) · [GitHub](https://github.com/talaygh) · [Tableau Public](https://public.tableau.com/app/profile/talay.kamali/vizzes) · [Email](mailto:talayapps@gmail.com)

If you found this useful — or have feedback on how I could improve it — I’d love to hear from you.
