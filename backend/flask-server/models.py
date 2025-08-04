# flask-server/models.py
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'

    id = db.Column(db.Integer, primary_key=True)
    spot_code = db.Column(db.String(10), unique=True, nullable=False)
    is_occupied = db.Column(db.Boolean, nullable=False)

    cars = db.relationship('Car', back_populates='current_spot', lazy=True)

class Car(db.Model):
    __tablename__ = 'car'

    car_number = db.Column(db.String(20), primary_key=True)
    created_at = db.Column(db.DateTime)
    current_spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'))

    current_spot = db.relationship('ParkingSpot', back_populates='cars', lazy=True)

class CarLog(db.Model):
    __tablename__ = 'car_log'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    is_entry = db.Column(db.Boolean, nullable=False)
    car_number = db.Column(db.String(20), db.ForeignKey('car.car_number'), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    created_at = db.Column(db.DateTime)
    deleted_at = db.Column(db.DateTime, nullable=True)
