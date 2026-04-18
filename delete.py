import sqlite3

vehicle_number = 'KL48L7987'  # Update with the plate number you want to delete

conn = sqlite3.connect("smarttoll.db")  # Your database file
cursor = conn.cursor()

# Deleting records related to the vehicle plate
try:
    cursor.execute("DELETE FROM vehicles WHERE plate = ?", (vehicle_number,))
    cursor.execute("DELETE FROM toll_logs WHERE plate = ?", (vehicle_number,))
    
    
    conn.commit()
    print(f"✅ Deleted all records related to vehicle plate: {vehicle_number}")
except Exception as e:
    print(f"❌ Error occurred: {e}")
finally:
    conn.close()
