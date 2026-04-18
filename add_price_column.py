import sqlite3

conn = sqlite3.connect("smarttoll.db")
cursor = conn.cursor()

# Try to add the 'price' column
try:
    cursor.execute("ALTER TABLE vehicles ADD COLUMN price INTEGER")
    print("✅ 'price' column added to vehicles table.")
except sqlite3.OperationalError as e:
    print("⚠️ Skipping: Column may already exist.")
    print("Error:", e)

conn.commit()
conn.close()
