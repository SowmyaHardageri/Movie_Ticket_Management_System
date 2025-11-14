from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_session import Session
import mysql.connector
from mysql.connector import Error
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
import secrets
import os

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)
app.config['SESSION_TYPE'] = 'filesystem'
Session(app)

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '****',  
    'database': 'dbms'
}

def get_db_connection():
    """Create and return database connection"""
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        if conn.is_connected():
            return conn
        return None
    except Error as e:
        print(f"Database connection error: {e}")
        print(f"Connection details: host={DB_CONFIG['host']}, user={DB_CONFIG['user']}, database={DB_CONFIG['database']}")
        return None
    except Exception as e:
        print(f"Unexpected error connecting to database: {e}")
        return None

def init_db_config():
    """Initialize database config from environment or keep defaults"""
    # Only override password if environment variable is set
    env_password = os.getenv('DB_PASSWORD')
    if env_password:
        DB_CONFIG['password'] = env_password

init_db_config()

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Home page - Show all movies"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return render_template('index.html', movies=[])
    
    try:
        cursor = conn.cursor(dictionary=True)
        # Get all movies with show availability
        cursor.execute("""
            SELECT m.*, COUNT(DISTINCT s.show_id) as show_count
            FROM Movies m
            LEFT JOIN Shows s ON m.movie_id = s.movie_id 
                AND s.show_date >= CURDATE()
            GROUP BY m.movie_id
            ORDER BY m.release_date DESC
        """)
        movies = cursor.fetchall()
        
        # Format release date for display
        for movie in movies:
            if isinstance(movie['release_date'], date):
                movie['release_date'] = movie['release_date'].strftime('%Y-%m-%d')
        
        cursor.close()
        conn.close()
        return render_template('index.html', movies=movies)
    except Error as e:
        flash(f'Error loading movies: {str(e)}', 'error')
        return render_template('index.html', movies=[])

@app.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    """Movie details page with showtimes"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('index'))
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get movie details
        cursor.execute("SELECT * FROM Movies WHERE movie_id = %s", (movie_id,))
        movie = cursor.fetchone()
        
        if not movie:
            flash('Movie not found', 'error')
            return redirect(url_for('index'))
        
        # Format dates
        if isinstance(movie['release_date'], date):
            movie['release_date'] = movie['release_date'].strftime('%Y-%m-%d')
        
        # Get available shows (next 7 days)
        today = date.today()
        week_from_today = today + timedelta(days=7)
        
        cursor.execute("""
            SELECT s.*, 
                   sc.screen_number, 
                   sc.projection_type,
                   c.name as theatre_name,
                   c.location as theatre_location,
                   sc.capacity,
                   COALESCE(s.seats_booked, 0) as seats_booked,
                   (sc.capacity - COALESCE(s.seats_booked, 0)) as available_seats
            FROM Shows s
            JOIN Screens sc ON s.screen_id = sc.screen_id
            JOIN Cinemas c ON sc.theatre_id = c.theatre_id
            WHERE s.movie_id = %s 
                AND s.show_date >= %s 
                AND s.show_date <= %s
            ORDER BY s.show_date, s.show_time
        """, (movie_id, today, week_from_today))
        
        shows = cursor.fetchall()
        
        # Group shows by date
        shows_by_date = {}
        for show in shows:
            show_date = show['show_date'].strftime('%Y-%m-%d') if isinstance(show['show_date'], date) else str(show['show_date'])
            if show_date not in shows_by_date:
                shows_by_date[show_date] = []
            shows_by_date[show_date].append(show)
        
        cursor.close()
        conn.close()
        
        return render_template('movie_details.html', movie=movie, shows_by_date=shows_by_date)
    except Error as e:
        flash(f'Error loading movie details: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/select-seats/<int:show_id>')
def select_seats(show_id):
    """Seat selection page"""
    if 'user_id' not in session:
        flash('Please login to book tickets', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('index'))
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get show details
        cursor.execute("""
            SELECT s.*, 
                   m.title as movie_title,
                   m.duration,
                   sc.screen_number,
                   sc.projection_type,
                   sc.capacity,
                   c.name as theatre_name,
                   c.location as theatre_location,
                   COALESCE(s.seats_booked, 0) as seats_booked
            FROM Shows s
            JOIN Movies m ON s.movie_id = m.movie_id
            JOIN Screens sc ON s.screen_id = sc.screen_id
            JOIN Cinemas c ON sc.theatre_id = c.theatre_id
            WHERE s.show_id = %s
        """, (show_id,))
        
        show = cursor.fetchone()
        
        if not show:
            flash('Show not found', 'error')
            return redirect(url_for('index'))
        
        # Get all seats for this screen, organized by row
        cursor.execute("""
            SELECT seat_id, seat_number, seat_type, is_accessible
            FROM Seats
            WHERE screen_id = %s
            ORDER BY 
                SUBSTRING(seat_number, 1, 1) ASC,
                CAST(SUBSTRING(seat_number, 2) AS UNSIGNED) ASC
        """, (show['screen_id'],))
        
        seats = cursor.fetchall()
        
        # Organize seats by row for better display
        seats_by_row = {}
        for seat in seats:
            row = seat['seat_number'][0]  # First character is row letter
            if row not in seats_by_row:
                seats_by_row[row] = []
            seats_by_row[row].append(seat)
        
        # Get booked seats for this show
        cursor.execute("""
            SELECT bs.seat_id
            FROM Booking_Seats bs
            JOIN Bookings b ON bs.booking_id = b.booking_id
            WHERE b.show_id = %s AND b.status = 'Confirmed'
        """, (show_id,))
        
        booked_seat_ids = {row['seat_id'] for row in cursor.fetchall()}
        
        # Mark seats as booked
        for seat in seats:
            seat['is_booked'] = seat['seat_id'] in booked_seat_ids
        
        # Format show date and time
        if isinstance(show['show_date'], date):
            show['show_date'] = show['show_date'].strftime('%B %d, %Y')
        if isinstance(show['show_time'], timedelta):
            show['show_time'] = str(show['show_time'])
        
        cursor.close()
        conn.close()
        
        return render_template('select_seats.html', show=show, seats=seats, seats_by_row=seats_by_row)
    except Error as e:
        flash(f'Error loading seats: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/booking/confirm', methods=['POST'])
def confirm_booking():
    """Confirm booking and process payment"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    data = request.json
    show_id = data.get('show_id')
    seat_ids = data.get('seat_ids', [])
    payment_method = data.get('payment_method', 'Card')
    
    if not show_id or not seat_ids:
        return jsonify({'success': False, 'message': 'Invalid booking data'}), 400
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get show price
        cursor.execute("SELECT price FROM Shows WHERE show_id = %s", (show_id,))
        show = cursor.fetchone()
        if not show:
            return jsonify({'success': False, 'message': 'Show not found'}), 404
        
        price_per_seat = float(show['price'])
        total_amount = price_per_seat * len(seat_ids)
        
        # Start transaction (autocommit is False by default in mysql-connector)
        conn.autocommit = False
        
        # Create booking
        cursor.execute("""
            INSERT INTO Bookings (user_id, show_id, status)
            VALUES (%s, %s, 'Pending')
        """, (session['user_id'], show_id))
        
        booking_id = cursor.lastrowid
        
        # Create booking seats and calculate total
        total_booking_amount = 0
        for seat_id in seat_ids:
            cursor.execute("""
                INSERT INTO Booking_Seats (booking_id, seat_id, price_at_booking)
                VALUES (%s, %s, %s)
            """, (booking_id, seat_id, price_per_seat))
            total_booking_amount += price_per_seat
        
        # Update booking status to Confirmed
        cursor.execute("""
            UPDATE Bookings SET status = 'Confirmed' WHERE booking_id = %s
        """, (booking_id,))
        
        # Create payment
        cursor.execute("""
            INSERT INTO Payments (booking_id, amount, payment_method, status)
            VALUES (%s, %s, %s, 'Completed')
        """, (booking_id, total_booking_amount, payment_method))
        
        # Commit transaction
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Booking confirmed successfully!',
            'booking_id': booking_id,
            'total_amount': total_booking_amount
        })
        
    except Error as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({'success': False, 'message': f'Booking failed: {str(e)}'}), 500

@app.route('/bookings')
def my_bookings():
    """User's booking history"""
    if 'user_id' not in session:
        flash('Please login to view bookings', 'warning')
        return redirect(url_for('login'))
    
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return redirect(url_for('index'))
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                b.booking_id,
                b.booking_date,
                b.status,
                m.title as movie_title,
                m.genre,
                s.show_date,
                s.show_time,
                s.price,
                c.name as theatre_name,
                c.location as theatre_location,
                sc.screen_number,
                p.amount,
                p.payment_method,
                p.status as payment_status,
                GROUP_CONCAT(DISTINCT st.seat_number ORDER BY st.seat_number SEPARATOR ', ') as seats
            FROM Bookings b
            JOIN Shows s ON b.show_id = s.show_id
            JOIN Movies m ON s.movie_id = m.movie_id
            JOIN Screens sc ON s.screen_id = sc.screen_id
            JOIN Cinemas c ON sc.theatre_id = c.theatre_id
            LEFT JOIN Payments p ON b.booking_id = p.booking_id
            LEFT JOIN Booking_Seats bs ON b.booking_id = bs.booking_id
            LEFT JOIN Seats st ON bs.seat_id = st.seat_id
            WHERE b.user_id = %s
            GROUP BY b.booking_id
            ORDER BY b.booking_date DESC
        """, (session['user_id'],))
        
        bookings = cursor.fetchall()
        
        # Format dates
        for booking in bookings:
            if isinstance(booking['show_date'], date):
                booking['show_date'] = booking['show_date'].strftime('%B %d, %Y')
            if isinstance(booking['booking_date'], datetime):
                booking['booking_date'] = booking['booking_date'].strftime('%B %d, %Y %I:%M %p')
            if isinstance(booking['show_time'], timedelta):
                booking['show_time'] = str(booking['show_time'])
        
        cursor.close()
        conn.close()
        
        return render_template('my_bookings.html', bookings=bookings)
    except Error as e:
        flash(f'Error loading bookings: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.route('/booking/cancel/<int:booking_id>', methods=['POST'])
def cancel_booking(booking_id):
    """Cancel a booking using stored procedure"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Please login first'}), 401
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Verify booking belongs to user
        cursor.execute("SELECT user_id FROM Bookings WHERE booking_id = %s", (booking_id,))
        booking = cursor.fetchone()
        
        if not booking or booking[0] != session['user_id']:
            return jsonify({'success': False, 'message': 'Unauthorized'}), 403
        
        # Call stored procedure to cancel booking
        cursor.callproc('ProcessBookingCancellation', [booking_id])
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': 'Booking cancelled successfully. Refund will be processed.'
        })
        
    except Error as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({'success': False, 'message': f'Cancellation failed: {str(e)}'}), 500

# ==================== AUTHENTICATION ====================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not email or not password:
            flash('Please fill all fields', 'error')
            return render_template('login.html')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return render_template('login.html')
        
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Users WHERE email = %s", (email,))
            user = cursor.fetchone()
            
            cursor.close()
            conn.close()
            
            if user:
                # Check if password matches (support both hashed and plain text for existing data)
                password_match = False
                stored_hash = user['password_hash']
                
                if stored_hash.startswith('hash_'):
                    # For existing demo data: password_hash is like "hash_alice123"
                    # User can enter either "alice123" or "hash_alice123"
                    password_without_hash = stored_hash[5:]  # Remove "hash_" prefix
                    password_match = (stored_hash == password or password_without_hash == password)
                else:
                    # For properly hashed passwords
                    try:
                        password_match = check_password_hash(stored_hash, password)
                    except:
                        # Fallback for plain text passwords in database
                        password_match = (stored_hash == password)
                
                if password_match:
                    session['user_id'] = user['user_id']
                    session['user_name'] = user['name']
                    session['user_email'] = user['email']
                    session['is_admin'] = bool(user.get('admin_access', False))
                    flash('Login successful!', 'success')
                    if session['is_admin']:
                        return redirect(url_for('admin_dashboard'))
                    return redirect(url_for('index'))
            
            flash('Invalid email or password', 'error')
            return render_template('login.html')
            
        except Error as e:
            flash(f'Login error: {str(e)}', 'error')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """User registration"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        
        if not all([name, email, phone, password, confirm_password]):
            flash('Please fill all fields', 'error')
            return render_template('signup.html')
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('signup.html')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return render_template('signup.html')
        
        try:
            cursor = conn.cursor()
            
            # Check if email already exists
            cursor.execute("SELECT user_id FROM Users WHERE email = %s", (email,))
            if cursor.fetchone():
                flash('Email already registered', 'error')
                cursor.close()
                conn.close()
                return render_template('signup.html')
            
            # Check if phone already exists
            cursor.execute("SELECT user_id FROM Users WHERE phone = %s", (phone,))
            if cursor.fetchone():
                flash('Phone number already registered', 'error')
                cursor.close()
                conn.close()
                return render_template('signup.html')
            
            # Hash password
            password_hash = generate_password_hash(password)
            
            # Insert user
            cursor.execute("""
                INSERT INTO Users (name, email, phone, password_hash)
                VALUES (%s, %s, %s, %s)
            """, (name, email, phone, password_hash))
            
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Registration successful! Please login', 'success')
            return redirect(url_for('login'))
            
        except Error as e:
            flash(f'Registration error: {str(e)}', 'error')
            return render_template('signup.html')
    
    return render_template('signup.html')

@app.route('/logout')
def logout():
    """User logout"""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

# ==================== API ROUTES ====================

@app.route('/api/search')
def search_movies():
    """Search movies API"""
    query = request.args.get('q', '').strip()
    
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM Movies 
            WHERE title LIKE %s OR genre LIKE %s OR language LIKE %s
            ORDER BY release_date DESC
        """, (f'%{query}%', f'%{query}%', f'%{query}%'))
        
        movies = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return jsonify(movies)
    except Error as e:
        return jsonify({'error': str(e)}), 500

@app.route('/test-db')
def test_db():
    """Test database connection - for debugging"""
    conn = get_db_connection()
    if not conn:
        return jsonify({
            'status': 'failed',
            'message': 'Database connection failed',
            'config': {
                'host': DB_CONFIG['host'],
                'user': DB_CONFIG['user'],
                'database': DB_CONFIG['database'],
                'password_set': 'Yes' if DB_CONFIG['password'] else 'No'
            }
        }), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("SELECT DATABASE()")
        db_name = cursor.fetchone()[0]
        cursor.execute("SHOW TABLES")
        tables = [table[0] for table in cursor.fetchall()]
        cursor.close()
        conn.close()
        
        return jsonify({
            'status': 'success',
            'message': 'Database connection successful!',
            'database': db_name,
            'tables': tables,
            'table_count': len(tables)
        })
    except Error as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500

# ==================== ADMIN ROUTES ====================

def admin_required(f):
    """Decorator to require admin access"""
    from functools import wraps
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin', False):
            flash('Admin access required', 'error')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/admin')
@admin_required
def admin_dashboard():
    """Admin dashboard"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return render_template('admin/dashboard.html', stats={})
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get statistics
        cursor.execute("SELECT COUNT(*) as count FROM Movies")
        total_movies = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Shows WHERE show_date >= CURDATE()")
        upcoming_shows = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Bookings WHERE status = 'Confirmed'")
        confirmed_bookings = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(*) as count FROM Users")
        total_users = cursor.fetchone()['count']
        
        cursor.execute("""
            SELECT SUM(p.amount) as total_revenue 
            FROM Payments p 
            WHERE p.status = 'Completed'
        """)
        revenue_result = cursor.fetchone()
        total_revenue = revenue_result['total_revenue'] or 0
        
        # Get recent bookings
        cursor.execute("""
            SELECT b.booking_id, u.name as user_name, m.title as movie_title, 
                   b.booking_date, b.status, p.amount
            FROM Bookings b
            LEFT JOIN Users u ON b.user_id = u.user_id
            JOIN Shows s ON b.show_id = s.show_id
            JOIN Movies m ON s.movie_id = m.movie_id
            LEFT JOIN Payments p ON b.booking_id = p.booking_id
            ORDER BY b.booking_date DESC
            LIMIT 10
        """)
        recent_bookings = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        stats = {
            'total_movies': total_movies,
            'upcoming_shows': upcoming_shows,
            'confirmed_bookings': confirmed_bookings,
            'total_users': total_users,
            'total_revenue': float(total_revenue)
        }
        
        return render_template('admin/dashboard.html', stats=stats, recent_bookings=recent_bookings)
    except Error as e:
        flash(f'Error loading dashboard: {str(e)}', 'error')
        return render_template('admin/dashboard.html', stats={}, recent_bookings=[])

@app.route('/admin/movies')
@admin_required
def admin_movies():
    """Admin movie management page"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return render_template('admin/movies.html', movies=[])
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Movies ORDER BY release_date DESC")
        movies = cursor.fetchall()
        
        for movie in movies:
            if isinstance(movie['release_date'], date):
                movie['release_date'] = movie['release_date'].strftime('%Y-%m-%d')
        
        cursor.close()
        conn.close()
        return render_template('admin/movies.html', movies=movies)
    except Error as e:
        flash(f'Error loading movies: {str(e)}', 'error')
        return render_template('admin/movies.html', movies=[])

@app.route('/admin/movies/add', methods=['GET', 'POST'])
@admin_required
def admin_add_movie():
    """Add new movie"""
    if request.method == 'POST':
        title = request.form.get('title')
        genre = request.form.get('genre')
        duration = request.form.get('duration')
        language = request.form.get('language')
        release_date = request.form.get('release_date')
        is_3d = request.form.get('is_3d') == 'on'
        
        if not all([title, genre, duration, language, release_date]):
            flash('Please fill all required fields', 'error')
            return render_template('admin/add_movie.html')
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return render_template('admin/add_movie.html')
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Movies (title, genre, duration, language, release_date, is_3d)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (title, genre, int(duration), language, release_date, is_3d))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Movie added successfully!', 'success')
            return redirect(url_for('admin_movies'))
        except Error as e:
            flash(f'Error adding movie: {str(e)}', 'error')
            conn.rollback()
            cursor.close()
            conn.close()
            return render_template('admin/add_movie.html')
    
    return render_template('admin/add_movie.html')

@app.route('/admin/movies/delete/<int:movie_id>', methods=['POST'])
@admin_required
def admin_delete_movie(movie_id):
    """Delete a movie"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM Movies WHERE movie_id = %s", (movie_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({'success': True, 'message': 'Movie deleted successfully'})
    except Error as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/shows')
@admin_required
def admin_shows():
    """Admin show management page"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return render_template('admin/shows.html', shows=[], movies=[], screens=[])
    
    try:
        cursor = conn.cursor(dictionary=True)
        
        # Get all shows with details
        cursor.execute("""
            SELECT s.*, m.title as movie_title, m.genre,
                   sc.screen_number, sc.projection_type,
                   c.name as theatre_name, c.location as theatre_location,
                   COALESCE(s.seats_booked, 0) as seats_booked,
                   sc.capacity
            FROM Shows s
            JOIN Movies m ON s.movie_id = m.movie_id
            JOIN Screens sc ON s.screen_id = sc.screen_id
            JOIN Cinemas c ON sc.theatre_id = c.theatre_id
            ORDER BY s.show_date DESC, s.show_time DESC
        """)
        shows = cursor.fetchall()
        
        # Get seat information for each show
        for show in shows:
            # Get total seats for this screen
            cursor.execute("SELECT COUNT(*) as total_seats FROM Seats WHERE screen_id = %s", (show['screen_id'],))
            total_seats_result = cursor.fetchone()
            show['total_seats'] = total_seats_result['total_seats'] if total_seats_result else 0
            
            # Get booked seats for this show
            
            cursor.execute("""
                SELECT st.seat_number, st.seat_type, u.name as user_name, u.email as user_email
                FROM Booking_Seats bs
                JOIN Bookings b ON bs.booking_id = b.booking_id
                JOIN Seats st ON bs.seat_id = st.seat_id
                LEFT JOIN Users u ON b.user_id = u.user_id
                WHERE b.show_id = %s AND b.status = 'Confirmed'
                ORDER BY st.seat_number
            """, (show['show_id'],))
            show['booked_seats'] = cursor.fetchall()
            
            # Get seat type breakdown
            cursor.execute("""
                SELECT seat_type, COUNT(*) as count
                FROM Seats
                WHERE screen_id = %s
                GROUP BY seat_type
            """, (show['screen_id'],))
            show['seat_type_breakdown'] = cursor.fetchall()
        
        # Get movies for dropdown
        cursor.execute("SELECT movie_id, title FROM Movies ORDER BY title")
        movies = cursor.fetchall()
        
        # Get screens for dropdown
        cursor.execute("""
            SELECT sc.screen_id, sc.screen_number, c.name as theatre_name
            FROM Screens sc
            JOIN Cinemas c ON sc.theatre_id = c.theatre_id
            ORDER BY c.name, sc.screen_number
        """)
        screens = cursor.fetchall()
        
        for show in shows:
            if isinstance(show['show_date'], date):
                show['show_date'] = show['show_date'].strftime('%Y-%m-%d')
            if isinstance(show['show_time'], timedelta):
                show['show_time'] = str(show['show_time'])
        
        cursor.close()
        conn.close()
        
        return render_template('admin/shows.html', shows=shows, movies=movies, screens=screens)
    except Error as e:
        flash(f'Error loading shows: {str(e)}', 'error')
        return render_template('admin/shows.html', shows=[], movies=[], screens=[])

@app.route('/admin/shows/add', methods=['GET', 'POST'])
@admin_required
def admin_add_show():
    """Add new show"""
    if request.method == 'POST':
        movie_id = request.form.get('movie_id')
        screen_id = request.form.get('screen_id')
        show_date = request.form.get('show_date')
        show_time = request.form.get('show_time')
        price = request.form.get('price')
        
        if not all([movie_id, screen_id, show_date, show_time, price]):
            flash('Please fill all required fields', 'error')
            return redirect(url_for('admin_shows'))
        
        conn = get_db_connection()
        if not conn:
            flash('Database connection failed', 'error')
            return redirect(url_for('admin_shows'))
        
        try:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Shows (movie_id, screen_id, show_date, show_time, price, seats_booked)
                VALUES (%s, %s, %s, %s, %s, 0)
            """, (int(movie_id), int(screen_id), show_date, show_time, float(price)))
            conn.commit()
            cursor.close()
            conn.close()
            
            flash('Show added successfully!', 'success')
            return redirect(url_for('admin_shows'))
        except Error as e:
            flash(f'Error adding show: {str(e)}', 'error')
            conn.rollback()
            cursor.close()
            conn.close()
            return redirect(url_for('admin_shows'))
    
    return redirect(url_for('admin_shows'))

@app.route('/admin/shows/cancel/<int:show_id>', methods=['POST'])
@admin_required
def admin_cancel_show(show_id):
    """Cancel a show and all its bookings"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'success': False, 'message': 'Database connection failed'}), 500
    
    try:
        cursor = conn.cursor()
        
        # Get all bookings for this show
        cursor.execute("SELECT booking_id FROM Bookings WHERE show_id = %s", (show_id,))
        bookings = cursor.fetchall()
        
        # Cancel all bookings using stored procedure
        for booking in bookings:
            try:
                cursor.callproc('ProcessBookingCancellation', [booking[0]])
            except:
                pass  # Continue even if some cancellations fail
        
        # Delete the show
        cursor.execute("DELETE FROM Shows WHERE show_id = %s", (show_id,))
        conn.commit()
        cursor.close()
        conn.close()
        
        return jsonify({
            'success': True,
            'message': f'Show cancelled successfully. {len(bookings)} bookings were cancelled and refunded.'
        })
    except Error as e:
        conn.rollback()
        cursor.close()
        conn.close()
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/admin/theatres')
@admin_required
def admin_theatres():
    """Admin theatre management"""
    conn = get_db_connection()
    if not conn:
        flash('Database connection failed', 'error')
        return render_template('admin/theatres.html', theatres=[])
    
    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM Cinemas ORDER BY name")
        theatres = cursor.fetchall()
        
        cursor.close()
        conn.close()
        return render_template('admin/theatres.html', theatres=theatres)
    except Error as e:
        flash(f'Error loading theatres: {str(e)}', 'error')
        return render_template('admin/theatres.html', theatres=[])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

