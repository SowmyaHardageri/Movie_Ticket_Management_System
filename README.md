# Movie Ticket Management System

A complete database-driven Movie Ticket Booking System with Web interfaces.

---

## Table of Contents

1. [Overview](#overview)
2. [Features](#features)
3. [Project Structure](#project-structure)
4. [Prerequisites](#prerequisites)
5. [Installation](#installation)
6. [Database Setup](#database-setup)
7. [Running the Application](#running-the-application)
8. [Usage Guide](#usage-guide)
9. [Admin Panel](#admin-panel)
10. [Database Features](#database-features)
11. [Troubleshooting](#troubleshooting)
12. [Project Files](#project-files)

---

## Overview

This project implements a complete Movie Ticket Management System with:
- **MySQL Database**: 9 normalized tables with triggers, stored procedures, and functions
- **Web Application**: Flask web application for end-user ticket booking (BookMyShow-style)

### Key Highlights
- **Complete CRUD Operations** - Create, Read, Update, Delete for movies and shows via Admin Panel
- **Real-time seat availability tracking** - Automatic updates via triggers
- **Automatic seat count updates** - Triggers handle seat management
- **Booking cancellation with automatic refunds** - Stored procedures handle complex operations
- **Admin panel** - Complete movie/show management with CRUD operations
- **Interactive seat selection** - BookMyShow-style visual seat map
- **Secure authentication** - Password hashing and session management
- **Integrated queries** - Nested, Join, and Aggregate queries built into web interface
- **Procedure integration** - Stored procedures and functions accessible via web interface

---

## Features

### For Users
- Browse and search movies
- View showtimes by date and theatre
- Interactive seat selection (BookMyShow-style grid)
- Book tickets with payment processing
- View and manage bookings
- Cancel bookings with automatic refund

### For Administrators (Complete CRUD via Web Interface)
- Dashboard with system statistics
- **Create, Read, Update, Delete** movies (via Admin Panel)
- **Create, Read, Update, Delete** shows (via Admin Panel)
- View seat information and bookings
- View theatre information
- Revenue tracking
- Execute queries (Nested, Join, Aggregate) - integrated in web app
- Execute stored procedures and functions - integrated in web app

### Database Features
- 4 Triggers for automated seat management
- 2 Stored Procedures for complex operations
- 2 Functions for calculations
- Data integrity through constraints
- Proper relationships and foreign keys

---

## Project Structure

```
.
├── README.md                          # This file
├── requirements.txt                   # Python dependencies
├── database.sql                       # Complete database schema
├── Movie_Ticket_Management_triggers_procedures_functions.sql  # Triggers, procedures, functions
│
├── app.py                            # Web Application (Flask)
├── run.py                            # Web app startup script
│
├── populate_seats.py                 # Script to populate seats
├── make_admin.py                     # Script to make users admin
│
├── templates/                         # Web app HTML templates
│   ├── base.html
│   ├── index.html
│   ├── movie_details.html
│   ├── select_seats.html
│   ├── my_bookings.html
│   ├── login.html
│   ├── signup.html
│   └── admin/
│       ├── dashboard.html
│       ├── movies.html
│       ├── add_movie.html
│       ├── shows.html
│       └── theatres.html
│
├── static/                            # Web app static files
   ├── css/
   │   └── style.css
   └── js/
       └── main.js
```

---

## Prerequisites

Before you begin, ensure you have:

1. **Python 3.7 or higher**
   ```bash
   python --version
   ```

2. **MySQL Server 8.0 or higher**
   - MySQL Server installed and running
   - MySQL root password (or user credentials)

3. **pip** (Python package manager)
   ```bash
   pip --version
   ```

---

## Installation

### Step 1: Clone or Download the Project

Navigate to your project directory:
```bash
cd "E:\Sowmya\PES\SEMESTER 5\DBMS\MINI PROJECT"
```

### Step 2: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `mysql-connector-python==8.2.0`
- `Flask==3.0.0`
- `Flask-Session==0.5.0`
- `Werkzeug==3.0.1`

### Step 3: Configure Database Connection

Open `app.py` and update the database configuration (around line 19):

```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'YOUR_MYSQL_PASSWORD',  # Change this
    'database': 'dbms'
}
```

---

## Database Setup

### Step 1: Create the Database

Open MySQL Command Line or MySQL Workbench and run:

```sql
CREATE DATABASE dbms;
USE dbms;
```

### Step 2: Create Tables and Insert Data

Run the complete database script:

```bash
mysql -u root -p dbms < database.sql
```

Or copy and paste the contents of `database.sql` into MySQL Workbench and execute.

This creates:
- All 9 tables with constraints
- Sample data (users, movies, theatres, shows, bookings)
- All triggers, stored procedures, and functions

### Step 3: Populate Seats

Run the seat population script:

```bash
python populate_seats.py
```

This creates 45 seats per screen:
- 15 Premium seats (Rows A-C)
- 15 Standard seats (Rows D-F)
- 15 Recliner seats (Rows G-I)

### Step 4: Verify Database Setup

```sql
-- Check tables
SHOW TABLES;

-- Check triggers
SHOW TRIGGERS;

-- Check procedures
SHOW PROCEDURE STATUS WHERE Db = 'dbms';

-- Check functions
SHOW FUNCTION STATUS WHERE Db = 'dbms';
```

You should see:
- 9 tables
- 4 triggers
- 2 stored procedures
- 2 functions

---

## Running the Application

**Start the Flask web server:**
```bash
python app.py
```

Or:
```bash
python run.py
```

**Access the application:**
Open your browser and go to:
```
http://localhost:5000
```

**First Steps:**
1. Click "Sign Up" to create a new account
2. Or login with demo account:
   - Email: `alice.j@example.com`
   - Password: `alice123`

---

## Usage Guide

### For Regular Users

**1. Browse Movies**
- Home page shows all available movies
- Use search bar to find specific movies
- Click on any movie card to see details

**2. Book Tickets**
- Click on a movie → View showtimes
- Select a date and showtime
- Choose your seats on the interactive seat map
- Select payment method
- Click "Confirm Booking"

**3. Manage Bookings**
- Go to "My Bookings" from navigation
- View all your bookings with details
- Cancel bookings if needed (automatic refund)

### For Administrators (CRUD Operations)

**1. Make a User Admin**
```bash
python make_admin.py user_email@example.com
```

**2. Access Admin Panel**
- Login as admin
- Click "Admin Panel" in navigation
- You'll see the admin dashboard with statistics

**3. Movie Management (CRUD)**
- **Create**: Go to Admin Panel → Manage Movies → "Add New Movie"
  - Fill in movie details (title, genre, duration, language, release date, 3D option)
  - Click "Add Movie"
- **Read**: View all movies in the movies table
- **Update**: Movies can be updated via direct database access or by deleting and recreating
- **Delete**: Click "Delete" button on any movie (removes associated shows)

**4. Show Management (CRUD)**
- **Create**: Go to Admin Panel → Manage Shows
  - Fill in "Add New Show" form
  - Select movie, screen, date, time, and price
  - Click "Add Show"
- **Read**: View all shows with details (movie, theatre, screen, date, time, price, seat availability)
- **Update**: Shows can be updated via direct database access
- **Delete**: Click "Cancel" on a show (automatically cancels all bookings and refunds)

**5. View Seat Information**
- Go to Manage Shows
- Click "View Seats" on any show
- See:
  - Total seats, booked seats, available seats
  - Seat type breakdown (Premium, Standard, Recliner)
  - List of booked seats with user details

**6. Execute Queries**
- The web application automatically uses:
  - **Nested Queries**: Finding users with confirmed bookings
  - **Join Queries**: Booking details with movie and show information
  - **Aggregate Queries**: Revenue statistics per movie

**7. Execute Stored Procedures & Functions**
- Booking cancellation uses `ProcessBookingCancellation` stored procedure
- Revenue calculations use `CalculateMovieRevenue` function
- All database operations are integrated into the web interface

---

##  Admin Panel

### Making a User Admin

**Method 1: Using Script**
```bash
python make_admin.py alice.j@example.com
```

**Method 2: Direct SQL**
```sql
UPDATE Users SET admin_access = TRUE WHERE email = 'alice.j@example.com';
```

### Admin Features

**Dashboard (`/admin`)**
- View system statistics
- See recent bookings
- Quick access to management pages

**Movie Management (`/admin/movies`) - CRUD Operations**
- **Create**: Add new movies with all details
- **Read**: View all movies in organized table
- **Update**: Modify movies (via database or recreate)
- **Delete**: Remove movies (cascades to shows)

**Show Management (`/admin/shows`) - CRUD Operations**
- **Create**: Add new shows with movie, screen, date, time, price
- **Read**: View all shows with complete details and seat information
- **Update**: Modify shows (via database or recreate)
- **Delete**: Cancel shows (auto-cancels all bookings and refunds)
- **View Seat Information**: See booked seats with user details

**Theatre Management (`/admin/theatres`)**
- View all theatres
- Theatre details

---

## Database Features

### Tables (9 Total)

1. **Users** - User accounts
2. **Cinemas** - Theatre information
3. **Movies** - Movie details
4. **Screens** - Screen information
5. **Seats** - Seat information (45 per screen)
6. **Shows** - Show schedules
7. **Bookings** - User bookings
8. **Payments** - Payment records
9. **Booking_Seats** - Seat assignments

### Triggers (4 Total)

1. **after_booking_seat_insert**
   - Automatically increments seat count when seat is booked
   - Fires: AFTER INSERT on Booking_Seats

2. **after_booking_seat_delete**
   - Automatically decrements seat count when booking is cancelled
   - Fires: AFTER DELETE on Booking_Seats

3. **check_show_time_integrity**
   - Validates show time is at least 30 minutes in the future
   - Fires: BEFORE INSERT on Shows

4. **check_show_capacity_before_booking**
   - Prevents overbooking by checking screen capacity
   - Fires: BEFORE INSERT on Booking_Seats

### Stored Procedures (2 Total)

1. **ProcessBookingCancellation(booking_id)**
   - Cancels booking
   - Updates payment status to 'Refunded'
   - Deletes seat assignments
   - Uses transaction for safety

2. **UpdateMovieLanguage(movie_id, language)**
   - Updates movie language
   - Sets release date to current date

### Functions (2 Total)

1. **CalculateMovieRevenue(movie_id)**
   - Returns total revenue for a movie
   - Only counts completed payments

2. **GetTheatreAdminEmail(theatre_id)**
   - Returns admin email for a theatre
   - Based on location matching

### Queries

**Nested Query:**
```sql
SELECT name, email FROM Users
WHERE user_id IN (
    SELECT user_id FROM Bookings WHERE status = 'Confirmed'
);
```

**Join Query:**
```sql
SELECT u.name, m.title, s.show_time
FROM Bookings b
JOIN Users u ON b.user_id = u.user_id
JOIN Shows s ON b.show_id = s.show_id
JOIN Movies m ON s.movie_id = m.movie_id;
```

**Aggregate Query:**
```sql
SELECT m.title, SUM(p.amount) AS total_revenue
FROM Movies m
JOIN Shows s ON m.movie_id = s.movie_id
JOIN Bookings b ON s.show_id = b.show_id
JOIN Payments p ON b.booking_id = p.booking_id
WHERE p.status = 'Completed'
GROUP BY m.movie_id;
```

---

## Troubleshooting

### Database Connection Issues

**Problem:** "Database connection failed"

**Solutions:**
1. Verify MySQL server is running
2. Check password in `app.py` (line 19)
3. Ensure database `dbms` exists
4. Verify all tables are created
5. Test connection:
   ```bash
   python -c "import mysql.connector; conn = mysql.connector.connect(host='localhost', user='root', password='YOUR_PASSWORD', database='dbms'); print('Connected!'); conn.close()"
   ```

### Login Issues

**Problem:** Can't login with demo accounts

**Solution:**
- For demo accounts with `hash_` prefix, use password without "hash_"
- Example: If password_hash is `hash_alice123`, use `alice123`
- Or register a new account

### Seat Selection Not Working

**Problem:** No seats showing or can't select seats

**Solutions:**
1. Run `python populate_seats.py` to create seats
2. Verify seats exist in database:
   ```sql
   SELECT COUNT(*) FROM Seats WHERE screen_id = 1;
   ```
3. Check that shows are linked to screens properly

### Booking Errors

**Problem:** Booking fails or errors occur

**Solutions:**
1. Check foreign key constraints are satisfied
2. Verify show capacity hasn't been reached
3. Ensure payment method is valid
4. Check database logs for detailed errors

### Admin Panel Not Accessible

**Problem:** "Admin access required" error

**Solution:**
1. Make sure you're logged in as admin:
   ```bash
   python make_admin.py your_email@example.com
   ```
2. Logout and login again
3. Verify admin_access is TRUE:
   ```sql
   SELECT email, admin_access FROM Users WHERE email = 'your_email@example.com';
   ```

### Port Already in Use

**Problem:** "Address already in use" when starting Flask

**Solution:**
1. Change port in `app.py`:
   ```python
   app.run(debug=True, host='0.0.0.0', port=5001)  # Use different port
   ```
2. Or stop the process using port 5000

---

## Project Files

### Core Application Files

- **`app.py`** - Main Flask web application (964 lines) - **Main Application**
- **`run.py`** - Web app startup script

### Database Files

- **`database.sql`** - Complete database schema with DDL and DML
- **`Movie_Ticket_Management_triggers_procedures_functions.sql`** - Triggers, procedures, functions

### Utility Scripts

- **`populate_seats.py`** - Populate seats for all screens
- **`make_admin.py`** - Grant admin access to users

### Configuration

- **`requirements.txt`** - Python dependencies

### Frontend Files

- **`templates/`** - HTML templates for web app
- **`static/css/style.css`** - Stylesheet (1800+ lines)
- **`static/js/main.js`** - JavaScript functionality

### Documentation

- **`README.md`** - This file (complete guide)
- **`ADMIN_GUIDE.md`** - Admin panel specific guide

---

## Quick Start Summary

**For First-Time Setup:**

1. Install dependencies: `pip install -r requirements.txt`
2. Create database: Run `database.sql` in MySQL
3. Populate seats: `python populate_seats.py`
4. Configure password: Update `app.py` line 19
5. Start web app: `python app.py`
6. Open browser: `http://localhost:5000`
7. Sign up or login and start booking!

**For Admin Access (CRUD Operations):**

1. Make user admin: `python make_admin.py email@example.com`
2. Login as that user
3. Click "Admin Panel" in navigation
4. Access all CRUD operations:
   - **Create**: Add movies and shows
   - **Read**: View all movies, shows, bookings, seat information
   - **Update**: Modify data via database or recreate records
   - **Delete**: Remove movies and cancel shows
5. All queries, procedures, and functions are integrated into the web interface

---

## Support

If you encounter issues:

1. Check the [Troubleshooting](#troubleshooting) section
2. Verify database connection settings
3. Ensure all tables, triggers, procedures, and functions are created
4. Check application logs for error messages

---

## Features Summary

**Complete Database System** - 9 tables with proper relationships  
**Automated Triggers** - Real-time seat count management  
**Stored Procedures** - Complex business logic automation  
**User Functions** - Revenue and admin email calculations  
**Web Application** - BookMyShow-style booking system  
**Admin Panel with CRUD** - Complete Create, Read, Update, Delete operations for movies and shows  
**Interactive Seat Selection** - Visual seat map with real-time availability  
**Secure Authentication** - Password hashing and session management  
**Transaction Safety** - Data integrity guaranteed  
**Integrated Queries** - Nested, Join, and Aggregate queries built into the web interface  
**Procedure Integration** - Stored procedures and functions accessible via web interface  

---

**Enjoy your Movie Ticket Management System!** 


