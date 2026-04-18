# routes/user_dashboard.py

from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.database import get_db
from toll_deduction import send_sms_alert  # reuse Twilio for alert
import sqlite3

user_bp = Blueprint('user_bp', __name__)

@user_bp.route('/user/<vehicle_number>', methods=['GET', 'POST'])
def user_dashboard(vehicle_number):
    conn = get_db()
    cursor = conn.cursor()

    # Get vehicle data
    cursor.execute("SELECT * FROM vehicle WHERE vehicle_number = ?", (vehicle_number,))
    vehicle = cursor.fetchone()

    if not vehicle:
        return "Vehicle not found.", 404

    if request.method == 'POST':
        amount = float(request.form['amount'])
        upi = request.form['upi']

        cursor.execute("""
            UPDATE vehicle SET wallet_balance = ?, wallet_active = 1, payment_method = ?
            WHERE vehicle_number = ?
        """, (amount, upi, vehicle_number))

        conn.commit()

        # Optional: notify admin
        admin_mobile = "YOUR_ADMIN_PHONE"
        msg = f"Vehicle {vehicle_number} has activated wallet with ₹{amount} via {upi}."
        send_sms_alert(admin_mobile, msg)

        flash("Wallet activated successfully!")
        return redirect(url_for('user_bp.user_dashboard', vehicle_number=vehicle_number))

    return render_template('user_dashboard.html', vehicle=vehicle)
