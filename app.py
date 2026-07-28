from flask import Flask, render_template, request, redirect, session, flash

from models import db, User, Trek, Booking

from datetime import datetime

from sqlalchemy import or_


# Create Flask App
app = Flask(__name__)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///trek.db'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

app.config['SECRET_KEY'] = 'your_secret_key'


# Connect Database To Flask
db.init_app(app)


# Create Tables Automatically
with app.app_context():
    db.create_all()

    # Create default admin if it doesn't exist
    admin = User.query.filter_by(email="sheikhasjad59@gmail.com").first()

    if admin is None:
        admin = User(
            name="Administrator",
            phone="9528323072",
            email="sheikhasjad59@gmail.com",
            password="Lameshit@59",
            role="admin",
            status="active"
        )

        db.session.add(admin)
        db.session.commit()
# home page route
@app.route("/")
def home():
    return redirect("/login")

# Register page Route
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    success = None
    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        email = request.form["email"]
        password = request.form["password"]
        role = request.form["role"]
        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:
            error = "Email is already registered."

        else:
            status = "active"

            if role == "staff":
                status = "pending"

            new_user = User(
                name=name,
                phone=phone,
                email=email,
                password=password,
                role=role,
                status=status
            )

            db.session.add(new_user)
            db.session.commit()

            if role == "staff":

                success = "Registration successful. Please wait for admin approval."

            else:

                success = "Registration successful. You can now login."

    return render_template(
        "register.html",
        error=error,
        success=success
    )

# Login page route
@app.route("/login", methods=["GET", "POST"]) 
def login():
    error = None

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:

            if user.status == "pending":
                error = "Your account is waiting for admin approval."

            elif user.status == "blocked":
                error = "Your account has been blocked. Please contact the administrator."

            else:
                session["user_id"] = user.user_id
                session["name"] = user.name
                session["role"] = user.role

                return redirect("/dashboard")

        else:
            error = "Invalid email or password."

        return render_template(
            "login.html",
            error=error
        )

    return render_template("login.html")

# Route for editing Profile
@app.route("/profile", methods=["GET", "POST"])
def profile():
    if "user_id" not in session:
        return redirect("/login")
    user = db.session.get(User, session["user_id"])
    error = None
    if request.method == "POST":
        new_email = request.form["email"]
        existing_user = User.query.filter_by(
            email=new_email
        ).first()
        if existing_user and existing_user.user_id != user.user_id:
            error = "Email already exists."
        else:
            user.name = request.form["name"]
            user.phone = request.form["phone"]
            user.email = new_email
            if request.form["password"]:
                user.password = request.form["password"]
            db.session.commit()
            session["name"] = user.name
            return redirect("/dashboard")
    return render_template(
        "profile.html",
        user=user,
        error=error
    )

# Route for staff approval
@app.route("/pending_staff")
def pending_staff():

    if "user_id" not in session:
        return redirect("/login")

    if session["role"] != "admin":
        return "Access Denied"

    staff_members = User.query.filter_by(
        role="staff",
        status="pending"
    ).all()

    return render_template(
        "pending_staff.html",
        staff_members=staff_members
    )

# Approval Route
@app.route("/approve_staff/<int:user_id>")
def approve_staff(user_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    staff = User.query.get(user_id)
    if staff and staff.role == "staff":
        staff.status = "active"
        db.session.commit()
    return redirect("/pending_staff")

# Dashboard Route
@app.route("/dashboard")
def dashboard():

    if "user_id" not in session:

        return redirect("/login")

    role = session["role"]

    if role == "admin":

        total_users = User.query.count()

        total_admins = User.query.filter_by(role="admin").count()

        total_staff = User.query.filter_by(role="staff").count()

        total_trekkers = User.query.filter_by(role="trekker").count()

        pending_staff = User.query.filter_by(
            role="staff",
            status="pending"
        ).count()

        total_treks = Trek.query.count()

        total_bookings = Booking.query.count()

        return render_template(
            "admin_dashboard.html",
            name=session["name"],
            total_users=total_users,
            total_admins=total_admins,
            total_staff=total_staff,
            total_trekkers=total_trekkers,
            pending_staff=pending_staff,
            total_treks=total_treks,
            total_bookings=total_bookings
        )

    elif session["role"] == "staff":

        assigned_treks = Trek.query.filter_by(
            staff_id=session["user_id"]
        ).all()

        total_assigned = len(assigned_treks)

        open_treks = sum(
            1 for trek in assigned_treks
            if trek.status == "open"
        )

        ongoing_treks = sum(
            1 for trek in assigned_treks
            if trek.status == "ongoing"
        )

        completed_treks = sum(
            1 for trek in assigned_treks
            if trek.status == "completed"
        )

        total_participants = Booking.query.join(Trek).filter(
            Trek.staff_id == session["user_id"]
        ).count()

        return render_template(
            "staff_dashboard.html",
            name=session["name"],
            assigned_treks=assigned_treks,
            total_assigned=total_assigned,
            open_treks=open_treks,
            ongoing_treks=ongoing_treks,
            completed_treks=completed_treks,
            total_participants=total_participants
        )
    else:

        booked_ids = db.session.query(
        Booking.trek_id
    ).filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status != "Cancelled"
    )

    available_treks = Trek.query.filter(
        Trek.status == "open",
        ~Trek.trek_id.in_(booked_ids)
    ).limit(4).all()

    total_available = Trek.query.filter_by(
        status="open"
    ).count()

    active_bookings = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status.in_(["Confirmed", "Pending"])
    ).count()

    completed_bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        booking_status="Completed"
    ).count()

    cancelled_bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        booking_status="Cancelled"
    ).count()

    return render_template(
        "trekker_dashboard.html",
        name=session["name"],
        available_treks=available_treks,
        total_available=total_available,
        active_bookings=active_bookings,
        completed_bookings=completed_bookings,
        cancelled_bookings=cancelled_bookings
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
        return redirect ("/treks")
    return render_template("add_trek.html")

# To view and search all treks
@app.route("/treks")
def view_treks():
    if "user_id" not in session:
        return redirect("/login")
    search = request.args.get("search", "")
    location = request.args.get("location", "")
    difficulty = request.args.get("difficulty", "")
    status = request.args.get("status", "")
    query = Trek.query
    if search:
        if search.isdigit():
            query = query.filter(
                or_(
                    Trek.trek_name.ilike(f"%{search}%"),
                    Trek.trek_id == int(search)
                )
            )
        else:
            query = query.filter(
                Trek.trek_name.ilike(f"%{search}%")
            )
    if location:
        query = query.filter(
            Trek.location == location
        )
    if difficulty:
        query = query.filter(
            Trek.difficulty == difficulty
        )
    if status:
        query = query.filter(
            Trek.status == status
        )
    treks = query.all()
    booked_trek_ids = []

    if "user_id" in session and session["role"] == "trekker":

        booked_trek_ids = [
            booking.trek_id
            for booking in Booking.query.filter(
                Booking.user_id == session["user_id"],
                Booking.booking_status != "Cancelled"
            ).all()
        ]
    locations = db.session.query(Trek.location).distinct().all()
    return render_template(
        "view_treks.html",
        treks=treks,
        locations=locations,
        search=search,
        location=location,
        difficulty=difficulty,
        status=status,
        booked_trek_ids=booked_trek_ids
    )
    
# route to delete trek.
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
        trek.duration_days = int(request.form["duration_days"])
        trek.price = float(request.form["price"])
        trek.total_slots = int(request.form["total_slots"])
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
        flash("Trek not found.", "danger")
        return redirect("/treks")
    if trek.available_slots <= 0:
        flash("No slots are available for this trek.", "warning")
        return redirect("/treks")
    existing_booking = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.trek_id == trek_id,
        Booking.booking_status != "Cancelled"
    ).first()
    if existing_booking:
        flash("You have already booked this trek.", "warning")
        return redirect("/treks")
    if session["role"] != "trekker":
        flash("Only trekkers can book treks.", "danger")
        return redirect("/dashboard")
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
    flash("🎉 Trek booked successfully!", "success")
    return redirect("/dashboard")

# Route for canceling the bookings
@app.route("/cancel_booking/<int:booking_id>")
def cancel_booking(booking_id):
    if "user_id" not in session:
        return redirect("/login")
    booking = Booking.query.get(booking_id)
    if not booking:
        return "Booking Not Found"
    # Security check
    if booking.user_id != session["user_id"]:
        return "Access Denied"
    trek = Trek.query.get(booking.trek_id)
    # Increase available slots
    booking.booking_status = "Cancelled"
    trek.available_slots += booking.seats_booked
    db.session.commit()
    flash("Booking cancelled successfully.", "success")
    return redirect("/active_bookings")
    

# Routes to show bookings of the Users
@app.route("/my_bookings")
def my_bookings():
    if "user_id" not in session:
        return redirect("/login")
    current_bookings = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status.in_(["Confirmed", "Pending"])
    ).all()
    completed_bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        booking_status="Completed"
    ).all()
    cancelled_bookings = Booking.query.filter_by(
        user_id=session["user_id"],
        booking_status="Cancelled"
    ).all()
    return render_template(
        "active_bookings.html",
        current_bookings=current_bookings,
        completed_bookings=completed_bookings,
        cancelled_bookings=cancelled_bookings,
        total_active=len(current_bookings),
        total_completed=len(completed_bookings),
        total_cancelled=len(cancelled_bookings)
    )

# Route to assign trek to Staff 
@app.route("/assign_trek", methods=["GET", "POST"])
def assign_trek():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    treks = Trek.query.filter(
        Trek.status.in_(["open", "ongoing"])
    ).all()
    staff_members = User.query.filter_by(
        role="staff",
        status="active"
    ).all()
    if request.method == "POST":
        trek_id = request.form["trek_id"]
        staff_id = request.form["staff_id"]
        trek = Trek.query.get(trek_id)
        trek.staff_id = staff_id
        db.session.commit()
        return redirect("/treks")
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

# Route to view trekkers in a staff
@app.route("/participants/<int:trek_id>")
def participants(trek_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "staff":
        return "Access Denied"
    trek = Trek.query.get(trek_id)
    if not trek:
        return "Trek Not Found"
    if trek.staff_id != session["user_id"]:
        return "You are not assigned to this trek."
    search = request.args.get("search", "")
    query = Booking.query.filter(
        Booking.trek_id == trek_id,
        Booking.booking_status == "Confirmed"
    )
    if search:
        query = query.join(User).filter(
            (User.name.ilike(f"%{search}%")) |
            (User.email.ilike(f"%{search}%")) |
            (User.phone.ilike(f"%{search}%"))
        )
    bookings = query.all()
    total_participants = len(bookings)
    paid_count = sum(
        1 for booking in bookings
        if booking.payment_status == "Paid"
    )
    pending_payment = sum(
        1 for booking in bookings
        if booking.payment_status == "Pending"
    )
    return render_template(
        "participants.html",
        trek=trek,
        bookings=bookings,
        search=search,
        total_participants=total_participants,
        paid_count=paid_count,
        pending_payment=pending_payment
    )

# Route to update trek status.
@app.route("/update_trek_status/<int:trek_id>", methods=["POST"])
def update_trek_status(trek_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "staff":
        return "Access Denied"
    trek = db.session.get(Trek, trek_id)
    if trek is None:
        return "Trek not found"
    if trek.staff_id != session["user_id"]:
        flash("You are not assigned to this trek.", 'danger')
        return redirect("/dashboard")
    # Prevent changing a final state
    if trek.status in ["completed", "cancelled"]:
        flash("This trek cannot be changes", 'danger')
        return redirect("/dashboard")
    new_status = request.form["status"]
    trek.status = new_status
    # Get all bookings for this trek
    bookings = Booking.query.filter_by(
        trek_id=trek.trek_id
    ).all()
    # If trek is completed
    if new_status == "completed":
        for booking in bookings:
            if booking.booking_status != "Cancelled":
                booking.booking_status = "Completed"
    # If trek is cancelled
    elif new_status == "cancelled":
        for booking in bookings:
            if booking.booking_status != "Cancelled":
                booking.booking_status = "Cancelled"
                # Restore slots only for active bookings
                trek.available_slots += booking.seats_booked
    db.session.commit()
    return redirect("/dashboard")

# Route to view all users.
@app.route("/view_users")
def view_users():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    search = request.args.get("search", "").strip()
    query = User.query.filter(User.role == "trekker")
    if search:
        if search.isdigit():
            query = query.filter(
                User.user_id == int(search)
            )
        else:
            query = query.filter(
                User.name.ilike(f"%{search}%")
            )
    users = query.all()
    return render_template(
        "view_users.html",
        users=users,
        search=search
    )

# Route to block Users.
@app.route("/block_user/<int:user_id>")
def block_user(user_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    user = db.session.get(User, user_id)
    if not user:
        return "User Not Found"
    # Don't allow admin to block another admin
    if user.role == "admin":
        return "Admin accounts cannot be blocked."
    user.status = "blocked"
    db.session.commit()
    return redirect("/view_users")

# Route to unblock the user.
@app.route("/unblock_user/<int:user_id>")
def unblock_user(user_id):
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    user = db.session.get(User, user_id)
    if not user:
        return "User Not Found"
    user.status = "active"
    db.session.commit()
    return redirect("/view_users")

# Routes to view all staff membersand their status
@app.route("/view_staff")
def view_staff():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    search = request.args.get("search", "").strip()
    query = User.query.filter_by(role="staff")
    if search:
        if search.isdigit():
            query = query.filter(
                User.user_id == int(search)
            )
        else:
            query = query.filter(
                User.name.ilike(f"%{search}%")
            )
    staff_members = query.all()
    return render_template(
        "view_staff.html",
        staff_members=staff_members,
        search=search
    )

# Route to view all bookings done till now by the users.
@app.route("/all_bookings")
def all_bookings():
    if "user_id" not in session:
        return redirect("/login")
    if session["role"] != "admin":
        return "Access Denied"
    search = request.args.get("search", "").strip()
    query = Booking.query
    if search:
        if search.isdigit():
            query = query.filter(
                Booking.booking_id == int(search)
            )
        else:
            query = query.join(User).join(Trek).filter(
                db.or_(
                    User.name.ilike(f"%{search}%"),
                    Trek.trek_name.ilike(f"%{search}%")
                )
            )
    bookings = query.all()
    return render_template(
        "view_bookings.html",
        bookings=bookings,
        search=search
    )

# Route to view all booked traks by the user in treks dashboard.
@app.route("/active_bookings")
def active_bookings():
    if "user_id" not in session:
        return redirect("/login")
    bookings = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status.in_(["Confirmed", "Pending"])
    ).all()
    return render_template(
        "active_bookings.html",
        bookings=bookings
    ) 

# Route to view all completed traks by the user in treks dashboard.
@app.route("/completed_bookings")
def completed_bookings():
    if "user_id" not in session:
        return redirect("/login")
    search = request.args.get("search", "")
    query = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status == "Completed"
    )
    if search:
        query = query.join(Trek).filter(
            Trek.trek_name.ilike(f"%{search}%")
        )
    bookings = query.all()
    return render_template(
        "completed_bookings.html",
        bookings=bookings,
        search=search
    )

# Route to view cancelled booking by the user.
@app.route("/cancelled_bookings")
def cancelled_bookings():
    if "user_id" not in session:
        return redirect("/login")
    search = request.args.get("search", "")
    query = Booking.query.filter(
        Booking.user_id == session["user_id"],
        Booking.booking_status == "Cancelled"
    )
    if search:
        query = query.join(Trek).filter(
            Trek.trek_name.ilike(f"%{search}%")
        )
    bookings = query.all()
    return render_template(
        "cancelled_bookings.html",
        bookings=bookings,
        search=search
    )
    
# Run Flask App
if __name__ == '__main__':
    app.run(debug=True)
# Starts Flask server


