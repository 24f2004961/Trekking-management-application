# 🏔 Trek Management System

A full-stack web application developed using Flask, SQLite, SQLAlchemy, HTML, CSS, and Bootstrap for managing trekking activities. The system provides dedicated dashboards for Admins, Staff, and Trekkers, making trek management simple and organized.

---

## 📌 Features

### 👨‍💼 Admin

- Secure login
- Dashboard with statistics
- Manage users
- Approve pending staff registrations
- Block / Unblock users
- Add new treks
- Edit trek details
- Delete treks
- Assign treks to staff
- View all bookings
- Search and filter treks

---

### 👨‍💻 Staff

- Secure login
- Personal dashboard
- View assigned treks
- View trek participants
- Edit profile

---

### 🥾 Trekker

- Register and login
- Browse available treks
- Book treks
- Prevent duplicate bookings
- Cancel bookings
- View Active Bookings
- View Completed Treks
- View Cancelled Bookings
- Edit profile
- Dashboard with booking statistics

---

## 🛠 Technology Stack

### Backend

- Python
- Flask
- SQLAlchemy
- SQLite

### Frontend

- HTML5
- CSS3
- Bootstrap 5
- Bootstrap Icons
- Jinja2 Templates

---

## 📂 Project Structure

```
Trek-Management-System/
│
├── app.py
├── models.py
├── trek.db
├── requirements.txt
│
├── templates/
│   ├── base.html
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── staff_dashboard.html
│   ├── trekker_dashboard.html
│   ├── add_trek.html
│   ├── edit_trek.html
│   ├── view_treks.html
│   ├── view_staff.html
│   ├── view_users.html
│   ├── active_bookings.html
│   ├── completed_bookings.html
│   ├── cancelled_bookings.html
│
├── static/
│   ├── css/
│   └── images/
│
└── README.md
```

---

## 👥 User Roles

### Admin

- Full access to the system
- Manage treks
- Manage staff
- Manage users
- View bookings

### Staff

- View assigned treks
- View participants
- Manage profile

### Trekker

- Book treks
- Cancel bookings
- Track trekking history
- Manage profile

---

## 🚀 Installation

Clone the repository

```bash
git clone https://github.com/24f2004961/trekking-management-application.git
```

Move into the project directory

```bash
cd Treaking_management_application_24f2004961
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the project

```bash
python app.py
```

Open your browser

```
http://127.0.0.1:5000
```

---

## 📸 Screens

![Login Page](static/screenshots/login%20page.png)
<h2 style="text-align: center;">Login Page</h2>

---

![Registration Page](static/screenshots/registration%20page.png)
<h2 style="text-align: center;">Registration Page</h2>

---

![Admin Dashboard](static/screenshots/admin%20dashboard.png)
<h2 style="text-align: center;">Admin Dashboard</h2>

---

![Staff Dashboard](static/screenshots/staff%20dashboard.png)
<h2 style="text-align: center;">Staff Dashboard</h2>

---

![Trekker Dashboard](static/screenshots/trekker%20dashboard.png)
<h2 style="text-align: center;">Trekker Dashboard</h2>

---

## 🔐 Security Features

- Session-based authentication
- Role-based authorization
- Staff approval system
- Duplicate booking prevention
- Booking ownership validation
- Email uniqueness validation

---

## ✨ Future Improvements

- Online payment integration
- Trek image gallery
- Email notifications
- Weather information
- Reviews and ratings
- QR code for bookings
- Download booking receipt
- Admin analytics dashboard

---

## 👨‍💻 Author

**Mohd Asjad**

Future Data Scientist

