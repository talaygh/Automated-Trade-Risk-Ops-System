USE trade_ops;

-- ============================================================
-- Automated Trade Risk Ops System
-- Dashboard-Ready SQL Views for Tableau
-- ============================================================


-- ------------------------------------------------------------
-- 1. Executive KPI Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_executive_kpis AS
SELECT
    COUNT(*) AS total_positions,
    COUNT(DISTINCT symbol) AS total_symbols,
    COUNT(DISTINCT sector) AS total_sectors,
    ROUND(SUM(ABS(market_value)), 2) AS gross_market_value,
    ROUND(SUM(market_value), 2) AS net_market_value,
    ROUND(SUM(unrealized_pnl), 2) AS total_unrealized_pnl,
    ROUND(AVG(unrealized_pnl), 2) AS avg_unrealized_pnl,
    ROUND(MAX(unrealized_pnl), 2) AS best_position_pnl,
    ROUND(MIN(unrealized_pnl), 2) AS worst_position_pnl
FROM positions;


-- ------------------------------------------------------------
-- 2. Position Risk Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_position_risk_summary AS
SELECT
    as_of_date,
    symbol,
    sector,
    asset_class,
    net_quantity,
    avg_price,
    market_price,
    market_value,
    unrealized_pnl,
    last_updated,

    CASE
        WHEN unrealized_pnl <= -10000 THEN 'High Loss'
        WHEN unrealized_pnl <= -5000 THEN 'Medium Loss'
        WHEN unrealized_pnl < 0 THEN 'Low Loss'
        ELSE 'Profitable'
    END AS pnl_risk_band,

    CASE
        WHEN ABS(market_value) >= 1000000 THEN 'Large Exposure'
        WHEN ABS(market_value) >= 250000 THEN 'Medium Exposure'
        ELSE 'Small Exposure'
    END AS exposure_band

FROM positions;


-- ------------------------------------------------------------
-- 3. Sector Exposure Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_sector_exposure_summary AS
SELECT
    sector,
    asset_class,
    COUNT(DISTINCT symbol) AS symbol_count,
    ROUND(SUM(market_value), 2) AS net_market_value,
    ROUND(SUM(ABS(market_value)), 2) AS gross_market_value,
    ROUND(SUM(unrealized_pnl), 2) AS total_unrealized_pnl
FROM positions
GROUP BY sector, asset_class;


-- ------------------------------------------------------------
-- 4. Risk Exceptions Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_risk_exceptions_summary AS
SELECT
    exception_date,
    symbol,
    exception_type,
    severity,
    actual_value,
    limit_value,
    ROUND(actual_value - limit_value, 2) AS threshold_excess,
    status,
    owner,
    created_at
FROM risk_exceptions;


-- ------------------------------------------------------------
-- 5. Risk Exception Counts
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_risk_exception_counts AS
SELECT
    severity,
    exception_type,
    status,
    owner,
    COUNT(*) AS exception_count
FROM risk_exceptions
GROUP BY severity, exception_type, status, owner;


-- ------------------------------------------------------------
-- 6. Risk Exceptions by Symbol
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_risk_exceptions_by_symbol AS
SELECT
    symbol,
    COUNT(*) AS exception_count,
    SUM(CASE WHEN severity = 'CRITICAL' THEN 1 ELSE 0 END) AS critical_count,
    SUM(CASE WHEN severity = 'HIGH' THEN 1 ELSE 0 END) AS high_count,
    SUM(CASE WHEN severity = 'MEDIUM' THEN 1 ELSE 0 END) AS medium_count,
    SUM(CASE WHEN severity = 'LOW' THEN 1 ELSE 0 END) AS low_count
FROM risk_exceptions
GROUP BY symbol;


-- ------------------------------------------------------------
-- 7. Broker Reconciliation Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_broker_reconciliation_summary AS
SELECT
    trade_id,
    break_type,
    internal_value,
    broker_value,
    severity,
    status,
    created_at
FROM reconciliation_breaks;


-- ------------------------------------------------------------
-- 8. Broker Reconciliation Counts
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_reconciliation_counts AS
SELECT
    severity,
    status,
    break_type,
    COUNT(*) AS break_count
FROM reconciliation_breaks
GROUP BY severity, status, break_type;


-- ------------------------------------------------------------
-- 9. Trade Activity Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_trade_activity_summary AS
SELECT
    trade_date,
    sector,
    asset_class,
    trade_status,
    broker,
    counterparty,
    COUNT(*) AS trade_count,
    ROUND(SUM(notional), 2) AS total_notional,
    ROUND(AVG(notional), 2) AS avg_notional
FROM raw_trades
GROUP BY trade_date, sector, asset_class, trade_status, broker, counterparty;


-- ------------------------------------------------------------
-- 10. Audit Log Summary
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_audit_log_summary AS
SELECT
    process_name,
    status,
    records_processed,
    message,
    created_at
FROM audit_log;


-- ------------------------------------------------------------
-- 11. Audit Status Counts
-- ------------------------------------------------------------
CREATE OR REPLACE VIEW vw_audit_status_counts AS
SELECT
    process_name,
    status,
    COUNT(*) AS event_count,
    MAX(created_at) AS latest_event_time
FROM audit_log
GROUP BY process_name, status;