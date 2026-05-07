import csv
import os
from datetime import datetime, timedelta
import random


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(DATA_DIR, exist_ok=True)

random.seed(42)

NUM_INTERNAL_TRADES = 250_000

symbols = [
    "AAPL", "MSFT", "NVDA", "TSLA", "AMZN",
    "GOOGL", "META", "AMD", "INTC", "ORCL",
    "CRM", "IBM", "JPM", "BAC", "GS",
    "MS", "V", "MA", "WMT", "COST",
    "HD", "XOM", "CVX", "UNH", "JNJ",
    "PFE", "KO", "PEP", "DIS", "NFLX"
]

symbol_metadata = {
    "AAPL": {"sector": "Technology", "asset_class": "Equity", "base_price": 195},
    "MSFT": {"sector": "Technology", "asset_class": "Equity", "base_price": 430},
    "NVDA": {"sector": "Technology", "asset_class": "Equity", "base_price": 900},
    "TSLA": {"sector": "Consumer Discretionary", "asset_class": "Equity", "base_price": 250},
    "AMZN": {"sector": "Consumer Discretionary", "asset_class": "Equity", "base_price": 185},
    "GOOGL": {"sector": "Communication Services", "asset_class": "Equity", "base_price": 170},
    "META": {"sector": "Communication Services", "asset_class": "Equity", "base_price": 500},
    "AMD": {"sector": "Technology", "asset_class": "Equity", "base_price": 160},
    "INTC": {"sector": "Technology", "asset_class": "Equity", "base_price": 35},
    "ORCL": {"sector": "Technology", "asset_class": "Equity", "base_price": 125},
    "CRM": {"sector": "Technology", "asset_class": "Equity", "base_price": 280},
    "IBM": {"sector": "Technology", "asset_class": "Equity", "base_price": 185},
    "JPM": {"sector": "Financials", "asset_class": "Equity", "base_price": 200},
    "BAC": {"sector": "Financials", "asset_class": "Equity", "base_price": 38},
    "GS": {"sector": "Financials", "asset_class": "Equity", "base_price": 420},
    "MS": {"sector": "Financials", "asset_class": "Equity", "base_price": 100},
    "V": {"sector": "Financials", "asset_class": "Equity", "base_price": 280},
    "MA": {"sector": "Financials", "asset_class": "Equity", "base_price": 460},
    "WMT": {"sector": "Consumer Staples", "asset_class": "Equity", "base_price": 65},
    "COST": {"sector": "Consumer Staples", "asset_class": "Equity", "base_price": 750},
    "HD": {"sector": "Consumer Discretionary", "asset_class": "Equity", "base_price": 350},
    "XOM": {"sector": "Energy", "asset_class": "Equity", "base_price": 115},
    "CVX": {"sector": "Energy", "asset_class": "Equity", "base_price": 160},
    "UNH": {"sector": "Healthcare", "asset_class": "Equity", "base_price": 520},
    "JNJ": {"sector": "Healthcare", "asset_class": "Equity", "base_price": 155},
    "PFE": {"sector": "Healthcare", "asset_class": "Equity", "base_price": 30},
    "KO": {"sector": "Consumer Staples", "asset_class": "Equity", "base_price": 62},
    "PEP": {"sector": "Consumer Staples", "asset_class": "Equity", "base_price": 175},
    "DIS": {"sector": "Communication Services", "asset_class": "Equity", "base_price": 105},
    "NFLX": {"sector": "Communication Services", "asset_class": "Equity", "base_price": 620}
}

traders = [
    "T001", "T002", "T003", "T004", "T005", "T006",
    "T007", "T008", "T009", "T010", "T011", "T012"
]

brokers = [
    "Goldman",
    "MorganStanley",
    "JPMSecurities",
    "Citi",
    "BankOfAmerica",
    "UBS",
    "Barclays",
    "DeutscheBank"
]

counterparties = [
    "NorthBridge Capital",
    "BlueRiver Asset Management",
    "Summit Ridge Fund",
    "Evergreen Partners",
    "Atlas Macro Fund",
    "Crescent Point Advisors",
    "HarborStone Investments",
    "Redwood Capital",
    "SilverLake Trading",
    "Meridian Global"
]

accounts = [
    "ACC1001", "ACC1002", "ACC1003", "ACC1004", "ACC1005",
    "ACC1006", "ACC1007", "ACC1008", "ACC1009", "ACC1010",
    "ACC2001", "ACC2002", "ACC2003", "ACC2004", "ACC2005",
    "ACC3001", "ACC3002", "ACC3003", "ACC3004", "ACC3005"
]

trade_statuses = ["BOOKED", "AMENDED", "PENDING", "CANCELLED"]
trade_status_weights = [88, 6, 4, 2]

quantity_choices = [50, 100, 200, 300, 500, 750, 1000, 1500, 2000, 2500]
quantity_weights = [8, 18, 20, 15, 14, 8, 7, 4, 4, 2]

start_date = datetime(2026, 5, 1)


def random_trade_timestamp():
    """
    Create realistic intraday timestamps over multiple trading days.
    Market session: 9:30 AM to 4:00 PM.
    """
    trading_day_offset = random.randint(0, 14)
    session_start = start_date + timedelta(days=trading_day_offset, hours=9, minutes=30)
    seconds_into_session = random.randint(0, int(6.5 * 60 * 60))
    return session_start + timedelta(seconds=seconds_into_session)


def generate_trade_price(symbol):
    """
    Generate symbol-specific prices around a base price.
    Most prices stay near base, with occasional wider variance
    to support realistic risk exceptions.
    """
    base_price = symbol_metadata[symbol]["base_price"]

    if random.random() < 0.96:
        price_multiplier = random.uniform(0.97, 1.03)
    else:
        price_multiplier = random.uniform(0.85, 1.15)

    return round(base_price * price_multiplier, 2)


def settlement_date_from_trade_date(trade_time):
    """
    Simple T+2 settlement assumption.
    """
    return (trade_time.date() + timedelta(days=2))


internal_trades = []

for i in range(1, NUM_INTERNAL_TRADES + 1):
    symbol = random.choice(symbols)
    trade_time = random_trade_timestamp()
    quantity = random.choices(quantity_choices, weights=quantity_weights)[0]
    price = generate_trade_price(symbol)
    notional = round(quantity * price, 2)
    metadata = symbol_metadata[symbol]

    internal_trades.append({
        "trade_id": f"TRD{i:06d}",
        "trade_date": trade_time.date(),
        "trade_time": trade_time.strftime("%Y-%m-%d %H:%M:%S"),
        "settlement_date": settlement_date_from_trade_date(trade_time),
        "symbol": symbol,
        "sector": metadata["sector"],
        "asset_class": metadata["asset_class"],
        "side": random.choices(["BUY", "SELL"], weights=[52, 48])[0],
        "quantity": quantity,
        "price": price,
        "notional": notional,
        "currency": "USD",
        "trader": random.choice(traders),
        "desk": metadata["sector"],
        "broker": random.choice(brokers),
        "counterparty": random.choice(counterparties),
        "account": random.choice(accounts),
        "trade_status": random.choices(trade_statuses, weights=trade_status_weights)[0],
        "source_file": "internal_trades.csv"
    })


# Create broker trades based on internal trades
broker_trades = []

for trade in internal_trades:
    broker_trades.append({
        "broker_trade_id": "BRK_" + trade["trade_id"],
        "trade_id": trade["trade_id"],
        "trade_date": trade["trade_date"],
        "settlement_date": trade["settlement_date"],
        "symbol": trade["symbol"],
        "sector": trade["sector"],
        "asset_class": trade["asset_class"],
        "side": trade["side"],
        "quantity": trade["quantity"],
        "price": trade["price"],
        "notional": trade["notional"],
        "currency": trade["currency"],
        "broker": trade["broker"],
        "counterparty": trade["counterparty"],
        "account": trade["account"],
        "trade_status": trade["trade_status"],
        "source_file": "broker_trades.csv"
    })


# ------------------------------------------------------------
# Add intentional broker reconciliation breaks
# ------------------------------------------------------------

# Quantity mismatches
for idx in [4, 1500, 3200, 7500, 12500, 22500, 50000, 85000, 120000, 175000]:
    broker_trades[idx]["quantity"] = broker_trades[idx]["quantity"] + random.choice([50, 100, 200, 500])
    broker_trades[idx]["notional"] = round(broker_trades[idx]["quantity"] * broker_trades[idx]["price"], 2)

# Price mismatches
for idx in [11, 2400, 6100, 15200, 31000, 64000, 99000, 143000, 188000, 210000]:
    broker_trades[idx]["price"] = round(broker_trades[idx]["price"] * random.uniform(1.02, 1.08), 2)
    broker_trades[idx]["notional"] = round(broker_trades[idx]["quantity"] * broker_trades[idx]["price"], 2)

# Account mismatches
for idx in [18, 4700, 9300, 27000, 56000, 78000, 134000, 166000, 199000, 230000]:
    broker_trades[idx]["account"] = "ACC9999"

# Side mismatches
for idx in [33, 5200, 11100, 36000, 71000, 112000, 158000, 201000]:
    broker_trades[idx]["side"] = "SELL" if broker_trades[idx]["side"] == "BUY" else "BUY"

# Counterparty mismatches
for idx in [120, 6400, 17700, 41200, 88000, 129000, 190000, 236000]:
    broker_trades[idx]["counterparty"] = "Unknown Counterparty"

# Trade status mismatches
for idx in [250, 7300, 28000, 67500, 115000, 151000, 207000]:
    broker_trades[idx]["trade_status"] = "AMENDED" if broker_trades[idx]["trade_status"] == "BOOKED" else "BOOKED"

# Missing broker trades
missing_broker_indexes = [25, 8800, 19000, 45500, 92000, 141000, 185000, 222000]
for idx in sorted(missing_broker_indexes, reverse=True):
    broker_trades.pop(idx)

# Duplicate broker trades
duplicate_indexes = [75, 13000, 39000, 102000, 170000]
for idx in duplicate_indexes:
    duplicate_trade = broker_trades[idx].copy()
    duplicate_trade["broker_trade_id"] = duplicate_trade["broker_trade_id"] + "_DUP"
    broker_trades.append(duplicate_trade)


# Write internal trades
internal_path = os.path.join(DATA_DIR, "internal_trades.csv")
with open(internal_path, "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=internal_trades[0].keys())
    writer.writeheader()
    writer.writerows(internal_trades)

# Write broker trades
broker_path = os.path.join(DATA_DIR, "broker_trades.csv")
with open(broker_path, "w", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=broker_trades[0].keys())
    writer.writeheader()
    writer.writerows(broker_trades)

print("Sample trade files created successfully.")
print(f"Internal trades: {len(internal_trades):,} -> {internal_path}")
print(f"Broker trades: {len(broker_trades):,} -> {broker_path}")