import sqlite3

conn = sqlite3.connect("smarttoll.db")
cursor = conn.cursor()

# Drop and recreate vehicles table
cursor.execute("DROP TABLE IF EXISTS vehicles")
cursor.execute("""
CREATE TABLE vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    plate TEXT UNIQUE,
    mobile TEXT,
    type TEXT,
    price INTEGER,
    balance INTEGER DEFAULT 200
)
""")
print("✅ vehicles table recreated with balance column")

# Drop and recreate toll_logs table
cursor.execute("DROP TABLE IF EXISTS toll_logs")
cursor.execute("""
CREATE TABLE toll_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    plate TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT,
    amount INTEGER,
    flagged INTEGER DEFAULT 0
)
""")
print("✅ toll_logs table recreated with flagged column")

conn.commit()
conn.close()
