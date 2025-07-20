from flask_sqlalchemy import SQLAlchemy
import enum 
from sqlalchemy import Column, Integer, String, ForeignKey, Float, DateTime, Enum 
import datetime
from flask_login import UserMixin

       ## Initialize SQLAlchemy ##

db = SQLAlchemy()

# Enum for Spot Status
class SpotStatus(enum.Enum):
    AVAILABLE = "O"
    UNAVAILABLE = "A"

# User MOdel 
class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(Integer, primary_key=True)
    username = db.Column(String, unique=True, nullable=False)
    password = db.Column(String,nullable=False)
    email = db.Column(String, unique=True, nullable=False)
    address = db.Column(String)
    state = db.Column(String)
    city = db.Column(String)
    role = db.Column(String,nullable=False, default = 'user')
    reservations = db.relationship('Reservation', back_populates='user')

    def __repr__(self):
        return f"<User {self.id} | {self.username} | {self.email}>"

# parking Lot Model
class ParkingLot(db.Model):
    __tablename__ = 'parking_lots'
    id = db.Column(Integer, primary_key=True)
    prime_location_name = db.Column(String, nullable=False)
    price = db.Column(String, nullable=False)
    address = db.Column(String, nullable=False)
    pin_code = db.Column(String, nullable=False)
    maximum_numberof_spots = db.Column(Integer, nullable=False)
    
    spots = db.relationship("ParkingSpot", back_populates="lot", cascade="all, delete-orphan")


# Parking Spot Model
class ParkingSpot(db.Model):
    __tablename__ = 'parking_spots'
    id = db.Column(Integer, primary_key=True)
    lot_id = db.Column(Integer, ForeignKey('parking_lots.id'), nullable=False)
    status = db.Column(Enum(SpotStatus), nullable=False, default=SpotStatus.AVAILABLE)
    price = db.Column(Float, nullable=False)

    lot = db.relationship("ParkingLot", back_populates="spots")
    reservations = db.relationship("Reservation", back_populates="spot", cascade="all, delete-orphan")   


# Reservation Model
class Reservation(db.Model):
    __tablename__ = 'reservations'
    id = db.Column(Integer, primary_key=True)
    spot_id = db.Column(Integer, ForeignKey('parking_spots.id'), nullable=False)
    user_id = db.Column(Integer, ForeignKey('users.id'), nullable=False)
    parking_timestamp = db.Column(DateTime, default=datetime.datetime.utcnow)
    leaving_timestamp = db.Column(DateTime, nullable=True)
    parking_cost = db.Column(Float, nullable=False)
    vehicle_number = db.Column(String, nullable=False)

    spot = db.relationship("ParkingSpot", back_populates="reservations")
    user = db.relationship("User", back_populates="reservations")



# DB Initializer
def init_db(app):
    db.init_app(app)
