DROP DATABASE IF EXISTS trade_ops;
CREATE DATABASE trade_ops;
USE trade_ops;

CREATE TABLE raw_trades (
    trade_id VARCHAR(50) PRIMARY KEY,
    trade_date DATE,
    trade_time DATETIME,
    settlement_date DATE,
    symbol VARCHAR(20),
    sector VARCHAR(100),
    asset_class VARCHAR(50),
    side VARCHAR(10),
    quantity INT,
    price DECIMAL(12,4),
    notional DECIMAL(18,2),
    currency VARCHAR(10),
    trader VARCHAR(50),
    desk VARCHAR(100),
    broker VARCHAR(50),
    counterparty VARCHAR(100),
    account VARCHAR(50),
    trade_status VARCHAR(30),
    source_file VARCHAR(100),
    load_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE broker_trades (
    broker_trade_id VARCHAR(50) PRIMARY KEY,
    trade_id VARCHAR(50),
    trade_date DATE,
    settlement_date DATE,
    symbol VARCHAR(20),
    sector VARCHAR(100),
    asset_class VARCHAR(50),
    side VARCHAR(10),
    quantity INT,
    price DECIMAL(12,4),
    notional DECIMAL(18,2),
    currency VARCHAR(10),
    broker VARCHAR(50),
    counterparty VARCHAR(100),
    account VARCHAR(50),
    trade_status VARCHAR(30),
    source_file VARCHAR(100),
    load_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE positions (
    position_id INT AUTO_INCREMENT PRIMARY KEY,
    as_of_date DATE,
    symbol VARCHAR(20),
    sector VARCHAR(100),
    asset_class VARCHAR(50),
    net_quantity INT,
    avg_price DECIMAL(12,4),
    market_price DECIMAL(12,4),
    market_value DECIMAL(18,2),
    unrealized_pnl DECIMAL(18,2),
    last_updated DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE risk_limits (
    limit_id INT AUTO_INCREMENT PRIMARY KEY,
    limit_name VARCHAR(100),
    symbol VARCHAR(20),
    limit_type VARCHAR(50),
    limit_value DECIMAL(18,2),
    warning_pct DECIMAL(5,2),
    is_active BOOLEAN DEFAULT TRUE
);

CREATE TABLE risk_exceptions (
    exception_id INT AUTO_INCREMENT PRIMARY KEY,
    exception_date DATE,
    symbol VARCHAR(20),
    exception_type VARCHAR(100),
    severity VARCHAR(20),
    actual_value DECIMAL(18,2),
    limit_value DECIMAL(18,2),
    status VARCHAR(30) DEFAULT 'OPEN',
    owner VARCHAR(50),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE reconciliation_breaks (
    break_id INT AUTO_INCREMENT PRIMARY KEY,
    trade_id VARCHAR(50),
    break_type VARCHAR(100),
    internal_value VARCHAR(150),
    broker_value VARCHAR(150),
    severity VARCHAR(20),
    status VARCHAR(30) DEFAULT 'OPEN',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE audit_log (
    audit_id INT AUTO_INCREMENT PRIMARY KEY,
    process_name VARCHAR(100),
    status VARCHAR(30),
    records_processed INT,
    message TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);