import os
import sqlite3
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from plate_recognition import extract_plate_number
from datetime import datetime
app = Flask(__name__)
app.secret_key = "your_secret_key"

IMAGE_FOLDER = "static/images"
images = sorted([f for f in os.listdir(IMAGE_FOLDER) if f.lower().endswith(('.png', '.jpg', '.jpeg'))])

# Updated toll prices
price_map = {
    "Light Motor Vehicle (Car/Jeep/Van)": 85,
    "Light Commercial Vehicles (Mini Bus/Light Goods Vehicle)": 140,
    "Two Axles (Bus/Truck)": 295,
    "Three Axles (Commercial Vehicle)": 320,
    "Heavy Construction Machinery": 460,
    "Oversized Vehicle (7 or more Axles)": 560
}

latest_vehicle_info = {
    "plate": "",
    "name": "",
    "mobile": "",
    "vtype": "",
    "price": "",
    "balance": "",
    "status": ""
}

last_registered = {}

@app.route("/")
def index():
    return render_template("index.html", images=images)

@app.route("/process-image", methods=["POST"])
def process_image():
    data = request.get_json()
    filename = data.get("filename")
    if not filename:
        return jsonify({"error": "No filename provided"}), 400

    image_path = os.path.join(IMAGE_FOLDER, filename)
    plate = extract_plate_number(image_path)

    # Always reset before processing
    latest_vehicle_info.update({
        "plate": "",
        "name": "",
        "mobile": "",
        "vtype": "",
        "price": "",
        "balance": "",
        "status": ""
    })

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    status = "❌ Not Detected"
    amount = 0
    flagged = 0

    if plate:
        conn = sqlite3.connect("smarttoll.db")
        cursor = conn.cursor()
        cursor.execute("SELECT name, plate, mobile, type, price, balance, wallet_active FROM vehicles WHERE plate = ?", (plate,))
        row = cursor.fetchone()

        if row:
            name, plate, mobile, vtype, price, balance, wallet_active = row
            price = int(price)
            balance = int(balance)

            if wallet_active != 1:
                status = "❌ Wallet Not Activated"
                flagged = 1
                latest_vehicle_info.update({
                    "plate": plate,
                    "name": "Unregistered (Wallet Not Activated)",
                    "mobile": "-",
                    "vtype": "-",
                    "price": "-",
                    "balance": "-",
                    "status": status
                })
                amount = 0
                result = f"{status} for {plate} (Flagged)"
            elif balance >= price:
                balance -= price
                cursor.execute("UPDATE vehicles SET balance = ? WHERE plate = ?", (balance, plate))
                conn.commit()
                    # ✅ Insert into toll_transactions (direct deduction)
                cursor.execute("""
                    INSERT INTO toll_transactions (plate, timestamp, amount, action)
                    VALUES (?, ?, ?, ?)
                """, (plate, timestamp, price, "deducted"))
                conn.commit()

                status = "✅ Toll Deducted"
                amount = price
                result = f"{status} for {plate}. New balance: ₹{balance}"
                flagged = 0
                latest_vehicle_info.update({
                    "plate": plate,
                    "name": name,
                    "mobile": mobile,
                    "vtype": vtype,
                    "price": price,
                    "balance": balance,
                    "status": status
                })
            else:
    # Try auto-recharge if enabled
                cursor.execute("SELECT auto_recharge_enabled, auto_recharge_amount FROM vehicles WHERE plate = ?", (plate,))
                ar_row = cursor.fetchone()
                auto_enabled, auto_amount = ar_row if ar_row else (0, 0)

                if auto_enabled and auto_amount:
                    balance += auto_amount
                    # Log the auto recharge event
                    cursor.execute("""
                        INSERT INTO toll_transactions (plate, timestamp, amount, action)
                        VALUES (?, ?, ?, ?)
                    """, (plate, timestamp, auto_amount, "auto_recharged"))
                    conn.commit()

                    flash(f"Auto recharge of ₹{auto_amount} applied.", "info")

                    if balance >= price:
                        balance -= price
                        cursor.execute("UPDATE vehicles SET balance = ? WHERE plate = ?", (balance, plate))
                        conn.commit()
                            # ✅ Insert into toll_transactions (auto recharge and deduction)
                        cursor.execute("""
                            INSERT INTO toll_transactions (plate, timestamp, amount, action)
                            VALUES (?, ?, ?, ?)
                        """, (plate, timestamp, price, "deducted"))
                        conn.commit()

                        status = "✅ Toll Deducted (Auto Recharge)"
                        flagged = 0
                        result = f"{status} for {plate}. Auto-recharged ₹{auto_amount}. New balance: ₹{balance}"
                    else:
                        status = "❌ Insufficient After Auto Recharge"
                        flagged = 1
                        result = f"{status} for {plate}. Needed ₹{price}, available ₹{balance} even after auto-recharge."
                else:
                    status = "❌ Insufficient Balance"
                    flagged = 1
                    result = f"{status} for {plate}. Required ₹{price}, Available ₹{balance}"

                amount = price
                latest_vehicle_info.update({
                    "plate": plate,
                    "name": name,
                    "mobile": mobile,
                    "vtype": vtype,
                    "price": price,
                    "balance": balance,
                    "status": status
                })

        else:
            # Not registered
            status = "❌ Not Registered"
            flagged = 1
            amount = 0
            result = f"{status} - {plate} not in database"
            latest_vehicle_info.update({
                "plate": plate,
                "name": "Unregistered",
                "mobile": "-",
                "vtype": "-",
                "price": "-",
                "balance": "-",
                "status": status
            })

        # Insert log
        cursor.execute("""
            INSERT INTO toll_logs (timestamp, plate, status, amount, flagged)
            VALUES (?, ?, ?, ?, ?)
        """, (timestamp, plate, status, amount, flagged))
        conn.commit()
        conn.close()
    else:
        result = "⚠️ Plate not detected."

    return jsonify({"plate": plate, "result": result})



@app.route("/latest_detection")
def latest_detection():
    return jsonify(latest_vehicle_info)

@app.route("/register", methods=["GET", "POST"])
def register():
    global last_registered
    if request.method == "POST":
        name = request.form["name"]
        plate = request.form["plate"].upper()
        mobile = request.form["mobile"]
        vtype = request.form["vtype"]
        price = price_map.get(vtype, 50)
        balance = 0  # Start with zero balance

        conn = sqlite3.connect("smarttoll.db")
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO vehicles (name, plate, mobile, type, price, balance, wallet_active)
                VALUES (?, ?, ?, ?, ?, ?, 0)
            """, (name, plate, mobile, vtype, price, balance))
            conn.commit()
            flash("✅ Vehicle registered successfully! Activation pending.", "success")
            last_registered = {
                "name": name, "plate": plate, "mobile": mobile, "type": vtype, "price": price, "balance": balance
            }
            # Store pop-up flag in session
            session['new_wallet_message'] = {
                "plate": plate,
                "message": f"Activate your digital wallet for vehicle: {plate}"
            }

            # ✅ Stay on register page
            return redirect(url_for("register"))

        except sqlite3.IntegrityError:
            flash("❌ This vehicle is already registered.", "error")
            last_registered = {}
            conn.close()
            return redirect(url_for("register"))

    return render_template("register.html", last_registered=last_registered)



@app.route("/user_dashboard/<plate>", methods=["GET", "POST"])
def user_dashboard(plate):
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    cursor.execute("SELECT name, plate, mobile, type, price, balance, wallet_active, upi_id FROM vehicles WHERE plate = ?", (plate,))
    vehicle = cursor.fetchone()
    conn.close()

    if not vehicle:
        flash("❌ Vehicle not found.", "error")
        return redirect(url_for("index"))

    name, plate, mobile, vtype, price, balance, wallet_active, upi_id = vehicle
    wallet_message = session.pop('new_wallet_message', None)

    if request.method == "POST":
        upi_id = request.form.get("upi_id")
        amount = request.form.get("amount")
        try:
            amount = int(amount)
            if amount < 100:
                flash("❌ Minimum amount to add is ₹100.", "error")
                return redirect(url_for("user_dashboard", plate=plate))
        except ValueError:
            flash("❌ Invalid amount entered.", "error")
            return redirect(url_for("user_dashboard", plate=plate))

        conn = sqlite3.connect("smarttoll.db")
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE vehicles
            SET wallet_active = 1, upi_id = ?, balance = balance + ?
            WHERE plate = ?
        """, (upi_id, amount, plate))
        conn.commit()
        conn.close()
        flash(f"✅ Wallet activated and ₹{amount} added for {plate}.", "success")
        return redirect(url_for("user_dashboard", plate=plate))

    # ✅ Always fetch toll history here for GET (and after POST redirect)
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, amount, action
        FROM toll_transactions
        WHERE plate = ?
        ORDER BY timestamp DESC
    """, (plate,))
    toll_history = cursor.fetchall()
    conn.close()

    return render_template("user_dashboard.html", vehicle={
        "name": name,
        "plate": plate,
        "mobile": mobile,
        "type": vtype,
        "price": price,
        "balance": balance,
        "wallet_active": wallet_active,
        "upi_id": upi_id
    }, wallet_message=wallet_message, toll_history=toll_history)



    return render_template("user_dashboard.html", vehicle={
        "name": name,
        "plate": plate,
        "mobile": mobile,
        "type": vtype,
        "price": price,
        "balance": balance,
        "wallet_active": wallet_active,
        "upi_id": upi_id
    }, wallet_message=wallet_message,toll_history=toll_history)


@app.route("/logs")
def logs():
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, plate, status, amount, flagged
        FROM toll_logs
        ORDER BY timestamp DESC
    """)
    logs = cursor.fetchall()
    conn.close()
    return render_template("logs.html", logs=logs)

@app.route("/violations")
def violations():
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT timestamp, plate, status, amount
        FROM toll_logs
        WHERE flagged = 1
        ORDER BY timestamp DESC
    """)
    violations = cursor.fetchall()
    conn.close()
    return render_template("violations.html", logs=violations)

@app.route("/slideshow")
def slideshow():
    return render_template("slideshow.html", images=images)

@app.route("/user/<plate>")
def user_redirect(plate):
    conn = sqlite3.connect("smarttoll.db")
    cursor = conn.cursor()
    cursor.execute("SELECT wallet_active FROM vehicles WHERE plate = ?", (plate,))
    result = cursor.fetchone()
    conn.close()

    if result:
        wallet_active = result[0]
        if wallet_active == 1:
            # Redirect to full dashboard if activated
            return redirect(url_for("user_dashboard", plate=plate))
        else:
            # Show activation message if not activated
            session['new_wallet_message'] = {
                "plate": plate,
                "message": f"Activate your digital wallet for vehicle: {plate}"
            }
            return redirect(url_for("user_dashboard", plate=plate))
    else:
        return "❌ Vehicle not found", 404


@app.route('/update_recharge_settings', methods=['POST'])
def update_recharge_settings():
    vehicle_number = request.form['vehicle_number']
    auto_enabled = 'auto_recharge_enabled' in request.form
    auto_amount = request.form['auto_recharge_amount']

    conn = sqlite3.connect('smarttoll.db')  # replace with your actual DB name
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE vehicles
        SET auto_recharge_enabled = ?, auto_recharge_amount = ?
        WHERE plate = ?
    """, (1 if auto_enabled else 0, auto_amount, vehicle_number))

    conn.commit()
    conn.close()

    flash("Auto recharge settings updated!", "success")
    return redirect(url_for('user_dashboard', plate=vehicle_number))



if __name__ == "__main__":
    app.run(debug=True)
