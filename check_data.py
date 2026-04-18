import sqlite3

conn = sqlite3.connect("smarttoll.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM toll_transactions")
rows = cursor.fetchall()

if rows:
    print("Data found in toll_transactions:")
    for row in rows:
        print(row)
else:
    print("No data found in toll_transactions.")

conn.close()
