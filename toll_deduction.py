import sqlite3
from twilio.rest import Client

# Twilio setup
account_sid = "AC62f58c4ab3c175583c88df56b4be65f3"
auth_token = "8751cda63590d9028f948e95246ff7dc"
twilio_number = "+17627752418"

def send_sms(to_number, plate, amount):
    client = Client(account_sid, auth_token)
    message = client.messages.create(
        body=f"Toll of ₹{amount} has been deducted for vehicle {plate}.",
        from_=twilio_number,
        to=f"+91{to_number}"
    )
    print("📩 SMS sent successfully!")

def check_and_deduct(plate_number):
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    
    cursor.execute("SELECT name, plate, mobile, type, price, wallet_balance, is_active FROM vehicles WHERE plate = ?", (plate_number,))
    result = cursor.fetchone()

    if result:
        name, plate, mobile, vtype, price, balance, is_active = result
        
        if is_active != 1:
            # Wallet not activated yet
            cursor.execute("""
                INSERT INTO toll_logs (plate, status, amount)
                VALUES (?, ?, ?)
            """, (plate, "Wallet Not Activated", 0))
            conn.commit()
            conn.close()
            return f"❌ Wallet not activated for {plate}. Toll deduction skipped."
        
        price = int(price)
        balance = int(balance)

        if balance >= price:
            balance -= price
            cursor.execute("UPDATE vehicles SET wallet_balance = ? WHERE plate = ?", (balance, plate))
            cursor.execute("""
                INSERT INTO toll_logs (plate, status, amount)
                VALUES (?, ?, ?)
            """, (plate, "Registered", price))
            conn.commit()

            send_sms(mobile, plate, price)
            conn.close()
            return f"✅ Toll of ₹{price} deducted for {plate} ({vtype}). New balance: ₹{balance}"
        else:
            # Insufficient balance
            cursor.execute("""
                INSERT INTO toll_logs (plate, status, amount)
                VALUES (?, ?, ?)
            """, (plate, "Insufficient Balance", 0))
            conn.commit()
            conn.close()
            return f"❌ Insufficient balance for {plate}. Toll deduction failed."
    else:
        cursor.execute("""
            INSERT INTO toll_logs (plate, status, amount)
            VALUES (?, ?, ?)
        """, (plate_number, "Not Registered", 0))
        conn.commit()
        conn.close()
        return "❌ Vehicle NOT REGISTERED."
