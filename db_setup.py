import sqlite3

conn = sqlite3.connect("smarttoll.db")
cursor = conn.cursor()

# Create vehicles table with wallet_active and upi_id fields
cursor.execute("""
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    plate TEXT UNIQUE,
    mobile TEXT,
    type TEXT,
    price INTEGER,
    balance INTEGER DEFAULT 0,
    wallet_active INTEGER DEFAULT 0,  -- 0 = inactive, 1 = active
    upi_id TEXT                      -- stores UPI payment ID once user adds it
)
""")

# Create toll_logs table with flagged field for violations
cursor.execute("""
CREATE TABLE IF NOT EXISTS toll_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT,
    amount INTEGER,
    flagged INTEGER DEFAULT 0  -- 0 = normal, 1 = violation or flagged
)
""")


# Toll transactions table
cursor.execute("""
CREATE TABLE IF NOT EXISTS toll_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT NOT NULL,
    timestamp TEXT NOT NULL,
    amount INTEGER NOT NULL,
    action TEXT NOT NULL  -- 'deducted' or 'auto_recharged'
)
""")

conn.commit()
conn.close()

print("✅ Database and tables created with updated schema.")
