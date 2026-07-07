from flask import Flask, render_template, request, redirect, session

from models import db, User, Trek, Booking

from datetime import datetime

# Create Flask App
app = Flask(__name__)

# Secret key to run Flask session
app.secret_key = "mysecretkey"


# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trek.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['SECRET_KEY'] = 'your_secret_key'


# Connect Database To Flask
db.init_app(app)


# Create Tables Automatically
with app.app_context():
    db.create_all()

# home page route
@app.route("/")
def home():
    return redirect("/login")

# Register page Route
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]

        phone = request.form["phone"]

        email = request.form["email"]

        password = request.form["password"]


        new_user = User(
            name=name,
            phone=phone,
            email=email,
            password=password,
            role="trekker"
        )

        db.session.add(new_user)

        db.session.commit()

        return "User Registered Successfully"
    return render_template("register.html")

# Login page route
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]

        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            session["user_id"] = user.user_id

            session["name"] = user.name

            session["role"] = user.role

            return redirect("/dashboard")

        else:

            return "Invalid Email or Password"

    return render_template("login.html")

# Dashboard Route
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect("/login")

    role = session["role"]

    if role == "admin":

        return render_template(
            "admin_dashboard.html",
            name=session["name"]
        )

    elif role == "staff":

        return render_template(
            "staff_dashboard.html",
            name=session["name"]
        )

    else:

        return render_template(
            "trekker_dashboard.html",
            name=session["name"]
        )
    
# Logout route
@app.route("/logout")
def logout():

    session.clear()

    return redirect("/login")

# add trek route
@app.route("/add_trek", methods=["GET", "POST"])
def add_trek():

    if "user_id" not in session:

        return redirect("/login")

    if session["role"] != "admin":

        return "Access Denied"

    if request.method == "POST":

        trek = Trek(

            trek_name=request.form["trek_name"],

            location=request.form["location"],

            difficulty=request.form["difficulty"],

            duration_days=int(request.form["duration_days"]),

            price=float(request.form["price"]),

            total_slots=int(request.form["total_slots"]),

            available_slots=int(request.form["total_slots"]),

            start_date = datetime.strptime(
                request.form["start_date"],
                "%Y-%m-%d"
            ).date(),

            end_date = datetime.strptime(
                request.form["end_date"],
                "%Y-%m-%d"
            ).date(),

            description=request.form["description"]

        )

        db.session.add(trek)

        db.session.commit()

        return "Trek Added Successfully"

    return render_template("add_trek.html")

# To view all treks
@app.route("/treks")
def view_treks():
    if "user_id" not in session:
        return redirect("/login")
    treks = Trek.query.all()
    return render_template(
        "view_treks.html",
        treks=treks
    )
    
# route to delete trek
@app.route("/delete_trek/<int:trek_id>")
def delete_trek(trek_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    trek = Trek.query.get(trek_id)
    if trek:
        db.session.delete(trek)
        db.session.commit()
    return redirect("/treks")

# Route to edit Treks
@app.route("/edit_trek/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    trek = Trek.query.get(trek_id)
    if request.method == "POST":
        trek.trek_name = request.form["trek_name"]
        trek.location = request.form["location"]
        trek.difficulty = request.form["difficulty"]
        trek.duration_days = request.form["duration_days"]
        trek.price = request.form["price"]
        trek.total_slots = request.form["total_slots"]
        trek.description = request.form["description"]
        db.session.commit()
        return redirect("/treks")
    return render_template(
        "edit_trek.html",
        trek=trek
    )

# Route for booking the Trek
@app.route("/book_trek/<int:trek_id>", methods=["GET"])
def book_trek(trek_id):
    if "user_id" not in session:
        return redirect("/login")
    trek = Trek.query.get(trek_id)
    if not trek:
        return "Trek Not Found"
    if trek.available_slots <= 0:
        return "No Slots Available"
    existing_booking = Booking.query.filter_by(
    user_id=session["user_id"],
    trek_id=trek_id
    ).first()
    if existing_booking:
        return "You Already Booked This Trek"
    if session["role"] != "trekker":
        return "Only Trekkers Can Book Treks"
    booking = Booking(
        user_id=session["user_id"],
        trek_id=trek.trek_id,
        booking_date=datetime.now(),
        seats_booked=1,
        booking_status="Confirmed",
        payment_status="Pending"
    )
    trek.available_slots -= 1
    db.session.add(booking)
    db.session.commit()
    return "Trek Booked Successfully"

# Routes to show bookings of the Users
@app.route("/my_bookings")
def my_bookings():
    if "user_id" not in session:
        return redirect("/login")
    bookings = Booking.query.filter_by(
        user_id=session["user_id"]
    ).all()
    return render_template(
        "my_bookings.html",
        bookings=bookings
    )

# Route to assign trek to Staff 
@app.route("/assign_trek", methods=["GET", "POST"])
def assign_trek():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    treks = Trek.query.all()
    staff_members = User.query.filter_by(
        role="staff"
    ).all()
    if request.method == "POST":
        trek_id = request.form["trek_id"]
        staff_id = request.form["staff_id"]
        trek = Trek.query.get(trek_id)
        trek.staff_id = staff_id
        db.session.commit()
        return "Trek Assigned Successfully"
    return render_template(
        "assign_trek.html",
        treks=treks,
        staff_members=staff_members
    )

# Route for staffs to see their assigned tasks.
@app.route("/assigned_treks")
def assigned_treks():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "staff":
        return "Access Denied"
    treks = Trek.query.filter_by(
        staff_id=session["user_id"]
    ).all()
    return render_template(
        "assigned_treks.html",
        treks=treks
    ) 

# Route to view all users.
@app.route("/view_users")
def view_users():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    users = User.query.all()
    return render_template(
        "view_users.html",
        users=users
    )
# Routes to view all staff membersand their status
@app.route("/view_staff")
def view_staff():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    staff_members = User.query.filter_by(
        role="staff"
    ).all()
    return render_template(
        "view_staff.html",
        staff_members=staff_members
    )
# Route to view Done till now by the users.
@app.route("/all_bookings")
def all_bookings():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    bookings = Booking.query.all()
    return render_template(
        "view_bookings.html",
        bookings=bookings
    )

# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)
# Starts Flask server


