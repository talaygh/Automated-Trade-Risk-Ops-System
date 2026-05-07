USE trade_ops;

SELECT
    symbol,
    net_quantity,
    avg_price,
    market_price,
    market_value,
    unrealized_pnl
FROM positions;