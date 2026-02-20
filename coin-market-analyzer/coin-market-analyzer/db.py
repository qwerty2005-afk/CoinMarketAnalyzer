import sqlite3
from config import DB_FILE

def init_db():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS coins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS price_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            coin_id INTEGER,
            min_price REAL,
            max_price REAL,
            avg_price REAL,
            date TEXT DEFAULT (DATETIME('now')),
            FOREIGN KEY(coin_id) REFERENCES coins(id)
        )
    """)
    conn.commit()
    conn.close()

def add_coin(name: str):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("INSERT OR IGNORE INTO coins (name) VALUES (?)", (name,))
    conn.commit()
    conn.close()

def get_coins():
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("SELECT id, name FROM coins")
    rows = cur.fetchall()
    conn.close()
    return rows

def save_price(coin_id, min_price, max_price, avg_price):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO price_readings (coin_id, min_price, max_price, avg_price)
        VALUES (?, ?, ?, ?)
    """, (coin_id, min_price, max_price, avg_price))
    conn.commit()
    conn.close()

def get_history(coin_id):
    conn = sqlite3.connect(DB_FILE)
    cur = conn.cursor()
    cur.execute("""
        SELECT min_price, max_price, avg_price, date
        FROM price_readings
        WHERE coin_id=?
        ORDER BY date
    """, (coin_id,))
    rows = cur.fetchall()
    conn.close()
    return rows

