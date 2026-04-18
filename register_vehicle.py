import sqlite3

def register_vehicle():
    name = input("Enter Owner Name: ")
    plate = input("Enter Vehicle Number Plate (e.g., MH12AB1234): ").upper()
    mobile = input("Enter Mobile Number: ")
    vtype = input("Enter Vehicle Type (Car/Bike/etc): ")

    try:
        conn = sqlite3.connect("smarttoll.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO vehicles (name, plate, mobile, type) VALUES (?, ?, ?, ?)", (name, plate, mobile, vtype))
        conn.commit()
        print("✅ Vehicle registered successfully!")
    except sqlite3.IntegrityError:
        print("❌ This vehicle is already registered.")
    finally:
        conn.close()

if __name__ == "__main__":
    register_vehicle()
