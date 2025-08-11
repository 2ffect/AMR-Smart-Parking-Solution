# flask-server/models.py
# DB 모델

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class ParkingSpot(db.Model):
    __tablename__ = 'parking_spot'
    id = db.Column(db.Integer, primary_key=True)
    spot_code = db.Column(db.String(10), unique=True, nullable=False)
    is_occupied = db.Column(db.Boolean, nullable=False)
    x = db.Column(db.Integer)
    y = db.Column(db.Integer)
    robot = db.Column(db.Boolean, nullable=False, default=False)

class Car(db.Model):
    __tablename__ = 'car'
    car_number = db.Column(db.String(20), primary_key=True)
    created_at = db.Column(db.DateTime)
    current_spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'))

    current_spot = db.relationship('ParkingSpot', backref='cars')

class CarLog(db.Model):
    __tablename__ = 'car_log'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    car_number = db.Column(db.String(20), nullable=False)
    spot_id = db.Column(db.Integer, db.ForeignKey('parking_spot.id'), nullable=False)
    action_type = db.Column(db.String(10), nullable=False)  # 'entry', 'exit', 'move'
    message = db.Column(db.String(100), nullable=True)  # 'A1 → B2' 같은 설명
    created_at = db.Column(db.DateTime, default=datetime.utcnow)