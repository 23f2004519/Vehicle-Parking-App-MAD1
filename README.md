# vehicle-parking-app
MAD 1 Project - Vehicle Parking System


#   Overview

This is a web-based app for managing parking spots. Admins can control everything like lots, spots, and users. Users can book and release spots, and view their parking history.

# Features

---- Admin Panel

Add/Edit/Delete parking lots
Generate parking spots automatically
View all registered users
Search parking lots
View all reservations (admin summary)

---- User Dashboard

Search parking areas
Book a spot
Release a booked spot
View parking history with timestamps and cost

---- Login/Signup with Role-based Access

Admin and User roles
Admin can't access user pages and vice versa

---- Models Used

User – username, email, password, role (admin/user), address, state, city

ParkingLot – prime location name, address, pin code, price, number of spots

ParkingSpot – lot id, status (Available/Unavailable), price

Reservation – spot id, user id, timestamps, vehicle number, cost


#   Technologies

Flask (Python backend)
SQLite (Database)
SQLAlchemy (ORM)
Flask-Login (User authentication)
Bootstrap 5 (Frontend UI)
Jinja2(For HTML templates)
.env (Secret key & config vars)

#    Milestones Covered

Database and Models banaye

User signup/login system ready kiya

Admin dashboard setup kiya for managing lots and spots

User dashboard banaya for booking and viewing history

Spot release logic implemented (duration aur cost calculation)

Search functionality add ki (by location and pin code)



#  Project Folder Structure (Important)


vehicle-parking-app/
│
├── app.py                     
├── .env                        
├── instance/
│   └── parking_app.db   
├── controllers/
│   ├── user_routes.py         
│   └── admin_routes.py        
├── models/
│   └── models.py              
├──templates/
│   ├── login.html
│   ├── sign_up.html
│   ├── user_base.html
│   ├── admin_base.html
│   ├── admin_dashboard.html
│   ├── user_dashboard.html
│   ├── edit_parking_lot.html
│   ├── admin_summary.html
│   ├── admin_spots.html
│   └── admin_users.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── img/
│       └── banner.png
├── requirements.txt
└── README.md


----Admin Login Info (Manually added in DB)

Email: admin@gmail.com
Password: admin123

# Future Scope

Add vehicle number dynamically in booking
Add charts for admin summary
Show current spot status live
Improve user profile features
Add forgot password feature

#   What I have Done in This Project:

--Designed the complete database structure
>>Created models for User, ParkingLot, ParkingSpot, and Reservation
>>Used relationships properly (like spot linked to lot, reservation linked to user & spot)

--Set up full authentication system
>>User registration and login
>>Role-based access (admin/user login redirects)

--Created separate dashboards
>>Admin Dashboard: to manage lots, spots, view users and full reservation summary
>>User Dashboard: to book/release spots and see history

--Implemented parking spot booking
>>Only available spots can be booked
>>Reservation stored with vehicle number and timestamp

--Added spot release logic
>>When user clicks "Release", it calculates duration and total cost
>>Updates spot status and saves leaving time

--Built search functionality
>>Admin and user can search by location or pin code
>>Admin search shows full results; user sees limited data

--Protected admin pages
>>Admin routes require login
>>Non-admins cannot access admin dashboard

--Flashed messages and validation
>>Used flash() to show alerts for success, errors, etc.

--Added clean UI with Bootstrap
>>All pages responsive and mobile-friendly
>>Used modals, cards, badges for better look

--Handled edge cases and errors
>>Prevented deletion of occupied spots
>>Shown fallback messages when no data is found

--Used .env and secret key properly
>>Managed Flask config securely

--Manually inserted admin user into DB
>>Created admin from Flask shell with proper role



#  ER-Diagram

![ER Diagram](static/img/ER_daigram.png)