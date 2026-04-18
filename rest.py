import sqlite3

conn = sqlite3.connect('smarttoll.db')
cursor = conn.cursor()

# Drop existing tables if they exist
cursor.execute("DROP TABLE IF EXISTS vehicle_data")
cursor.execute("DROP TABLE IF EXISTS vehicle_passages")

# Recreate vehicle_data table
cursor.execute('''
    CREATE TABLE vehicle_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        vehicle_type TEXT,
        image_path TEXT,
        wallet_amount INTEGER DEFAULT 0,
        wallet_active INTEGER DEFAULT 0,
        status TEXT DEFAULT 'unregistered'
    )
''')

# Recreate vehicle_passages table
cursor.execute('''
    CREATE TABLE vehicle_passages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate_number TEXT,
        timestamp TEXT,
        vehicle_type TEXT,
        toll_deducted INTEGER,
        status TEXT
    )
''')

conn.commit()
conn.close()

print("✅ smarttoll.db tables have been reset and recreated.")
