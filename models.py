from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    vehicle_number = db.Column(db.String(20), unique=True)
    mobile_number = db.Column(db.String(15))
    wallet_balance = db.Column(db.Float)
    is_activated = db.Column(db.Boolean, default=False)

class TollTransaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    vehicle_number = db.Column(db.String(20))
    amount = db.Column(db.Float)
    date = db.Column(db.String(50))
    lane = db.Column(db.String(20))
