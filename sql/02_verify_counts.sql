USE trade_ops;

SELECT COUNT(*) AS internal_trades
FROM raw_trades;

SELECT COUNT(*) AS broker_trades
FROM broker_trades;

SELECT COUNT(*) AS positions
FROM positions;

SELECT COUNT(*) AS risk_exceptions
FROM risk_exceptions;

SELECT COUNT(*) AS reconciliation_breaks
FROM reconciliation_breaks;