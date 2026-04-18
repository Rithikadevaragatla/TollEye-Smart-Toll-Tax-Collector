import sqlite3

conn = sqlite3.connect("smarttoll.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE vehicles ADD COLUMN wallet TEXT DEFAULT 'inactive'")
    print("✅ 'wallet' column added to vehicles table.")
except sqlite3.OperationalError as e:
    print("⚠️ Column may already exist. Skipping.")
    print("Error:", e)

conn.commit()
conn.close()
