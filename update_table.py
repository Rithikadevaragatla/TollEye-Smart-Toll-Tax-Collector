import sqlite3

# Connect to your database
conn = sqlite3.connect('smarttoll.db')  # Use your actual DB name
cursor = conn.cursor()

# Add new columns
try:
    cursor.execute("ALTER TABLE vehicles ADD COLUMN auto_recharge_enabled INTEGER DEFAULT 0;")
    cursor.execute("ALTER TABLE vehicles ADD COLUMN auto_recharge_amount INTEGER DEFAULT 0;")
    conn.commit()
    print("✅ Columns added successfully!")
except Exception as e:
    print(f"❌ Error: {e}")

conn.close()
