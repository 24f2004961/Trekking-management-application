from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


# USERS TABLE

class User(db.Model):

    __tablename__ = "users"

    user_id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(255),
        nullable=False
    )

    phone = db.Column(
        db.String(15)
    )

    role = db.Column(
        db.String(20),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        default="active"
    )

    bookings = db.relationship(
        "Booking",
        backref="user",
        lazy=True
    )

    assigned_treks = db.relationship(
        "Trek",
        foreign_keys="Trek.staff_id",
        back_populates="staff",
        lazy=True
    )

# TREKS TABLE

class Trek(db.Model):

    __tablename__ = "treks"

    trek_id = db.Column(
        db.Integer,
        primary_key=True
    )

    trek_name = db.Column(
        db.String(150),
        nullable=False
    )

    location = db.Column(
        db.String(150)
    )

    difficulty = db.Column(
        db.String(50)
    )

    duration_days = db.Column(
        db.Integer
    )

    price = db.Column(
        db.Float
    )

    total_slots = db.Column(
        db.Integer
    )

    available_slots = db.Column(
        db.Integer
    )

    start_date = db.Column(
        db.Date
    )

    end_date = db.Column(
        db.Date
    )

    description = db.Column(
        db.Text
    )

    status = db.Column(
        db.String(20),
        default="open"
    )

    staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id")
    )
    
    bookings = db.relationship(
        "Booking",
        backref="trek",
        lazy=True
    )

    staff = db.relationship(
        "User",
        foreign_keys=[staff_id],
        back_populates="assigned_treks"
    )


# BOOKINGS TABLE

class Booking(db.Model):

    __tablename__ = "bookings"

    booking_id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.user_id")
    )

    trek_id = db.Column(
        db.Integer,
        db.ForeignKey("treks.trek_id")
    )

    booking_date = db.Column(
        db.DateTime
    )

    seats_booked = db.Column(
        db.Integer
    )

    booking_status = db.Column(
        db.String(20)
    )

    payment_status = db.Column(
        db.String(20)
    )