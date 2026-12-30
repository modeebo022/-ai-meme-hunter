import sqlite3, json, os
from config import DATABASE_PATH

def connect():
    con = sqlite3.connect(DATABASE_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute('''CREATE TABLE IF NOT EXISTS signals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token_address TEXT NOT NULL,
            symbol TEXT,
            name TEXT,
            pair_address TEXT,
            pair_url TEXT,
            created_at INTEGER,
            observed_at INTEGER,
            price_usd REAL,
            liquidity_usd REAL,
            volume_24h REAL,
            buys_1h INTEGER,
            sells_1h INTEGER,
            score INTEGER,
            entry_price REAL,
            stop_price REAL,
            target_price REAL,
            status TEXT DEFAULT 'OPEN',
            outcome_pct REAL,
            raw_json TEXT,
            UNIQUE(token_address, pair_address, observed_at)
        )''')

def add_signal(s):
    with connect() as con:
        con.execute('''INSERT OR IGNORE INTO signals
        (token_address,symbol,name,pair_address,pair_url,created_at,observed_at,
         price_usd,liquidity_usd,volume_24h,buys_1h,sells_1h,score,entry_price,
         stop_price,target_price,raw_json)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)''',
        (s["token_address"],s["symbol"],s["name"],s["pair_address"],s["pair_url"],
         s["created_at"],s["observed_at"],s["price_usd"],s["liquidity_usd"],
         s["volume_24h"],s["buys_1h"],s["sells_1h"],s["score"],s["entry_price"],
         s["stop_price"],s["target_price"],json.dumps(s["raw"])))

def get_signals(limit=500):
    with connect() as con:
        return [dict(r) for r in con.execute(
            "SELECT * FROM signals ORDER BY observed_at DESC LIMIT ?", (limit,)).fetchall()]

def update_open_outcomes(current_prices):
    # Paper-trade outcomes are marked when SL or TP is crossed.
    with connect() as con:
        rows = con.execute("SELECT * FROM signals WHERE status='OPEN'").fetchall()
        for r in rows:
            p = current_prices.get(r["token_address"])
            if p is None: continue
            if p <= r["stop_price"]:
                con.execute("UPDATE signals SET status='STOPPED', outcome_pct=? WHERE id=?",
                            ((p/r["entry_price"]-1)*100, r["id"]))
            elif p >= r["target_price"]:
                con.execute("UPDATE signals SET status='TARGET_HIT', outcome_pct=? WHERE id=?",
                            ((p/r["entry_price"]-1)*100, r["id"]))
