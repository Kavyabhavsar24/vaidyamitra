import os
import sys
import sqlite3
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, flash, send_from_directory
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
import openai
import json

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "vaidyamitra-secret-key")
app.config['DEBUG'] = True  # Set to False in production
app.config['PYTHON_VERSION'] = '.'.join(map(str, sys.version_info[:3]))
app.config['FLASK_VERSION'] = '2.0.1'  # Update this to match your Flask version

# Initialize Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# User model
class User(UserMixin):
    def __init__(self, id, username, email, password_hash):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    @staticmethod
    def get(user_id):
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE id = ?', (user_id,)).fetchone()
        conn.close()
        if user is None:
            return None
        return User(id=user['id'], username=user['username'], email=user['email'], password_hash=user['password'])

@login_manager.user_loader
def load_user(user_id):
    return User.get(user_id)

# Vite asset loading
def vite_asset(path):
    manifest_path = os.path.join(app.static_folder, 'dist', 'manifest.json')
    if not os.path.exists(manifest_path):
        return url_for('static', filename=f'src/{path}')

    with open(manifest_path) as f:
        manifest = json.load(f)
    
    entry = manifest.get(f'src/{path}')
    if not entry:
        return url_for('static', filename=f'src/{path}')

    return url_for('static', filename=f'dist/{entry["file"]}')

@app.context_processor
def inject_vite_asset():
    return dict(vite_asset=vite_asset)

# Initialize OpenAI (updated to new OpenAI API format)
openai.api_key = os.getenv("OPENAI_API_KEY")

# Ensure the instance folder exists
os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)

# Database setup
def get_db_connection():
    try:
        # Ensure instance directory exists
        instance_path = os.path.join(app.root_path, 'instance')
        os.makedirs(instance_path, exist_ok=True)
        
        # Set up database path
        db_path = os.path.join(instance_path, 'vaidyamitra.db')
        print(f"Database path: {db_path}")  # Debugging
        
        # Connect to database
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        return conn
    except Exception as e:
        print(f"Error connecting to database: {str(e)}")
        raise

def init_db():
    """Initialize the database with required tables and sample data."""
    conn = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Enable foreign key constraints
        cursor.execute('PRAGMA foreign_keys = ON')
        
        # Table creation queries
        tables = [
            # Users table
            '''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1,
                is_authenticated BOOLEAN DEFAULT 1,
                is_anonymous BOOLEAN DEFAULT 0
            )
            ''',
            
            # Doctor profiles table
            '''
            CREATE TABLE IF NOT EXISTS doctor_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                full_name TEXT NOT NULL,
                specialization TEXT NOT NULL,
                hospital TEXT,
                experience_years INTEGER,
                consultation_fee REAL,
                bio TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
            ''',
            
            # Doctors table
            '''
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                location TEXT NOT NULL,
                latitude REAL,
                longitude REAL,
                contact TEXT,
                image_path TEXT
            )
            '''
        ]
        
        # Execute all table creation queries
        for table_query in tables:
            try:
                cursor.execute(table_query)
            except sqlite3.Error as e:
                print(f"Error creating table: {e}")
                if conn:
                    conn.rollback()
                raise
        
        # Create schemes table separately to avoid syntax issues
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS schemes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT NOT NULL,
                link TEXT
            )
        ''')
        
        # Commit table creation
        conn.commit()
        print("Database tables created successfully")
        
        # Insert sample data
        insert_sample_data(conn, cursor)
        
        return True
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        if conn:
            conn.rollback()
        return False
    finally:
        if conn:
            conn.close()

def insert_sample_data(conn, cursor):
    """Insert sample data into the database if tables are empty"""
    try:
        # Insert sample doctors if table is empty
        cursor.execute("SELECT COUNT(*) FROM doctors")
        if cursor.fetchone()[0] == 0:
            sample_doctors = [
                # General Physicians
                ("Dr. Rajiv Malhotra", "General Physician", "Delhi", 28.6139, 77.2090, "+91 98 7654 3210", "dr_rajiv_malhotra.jpg"),
                ("Dr. Priya Sharma", "General Physician", "Mumbai", 19.0760, 72.8777, "+91 99 8765 4321", "dr_priya_sharma.jpg"),
                ("Dr. Amit Patel", "Cardiologist", "Mumbai", 19.0759, 72.8776, "+91 98 7654 3211", "dr_amit_patel.jpg"),
                ("Dr. Anjali Desai", "Cardiologist", "Bangalore", 12.9716, 77.5946, "+91 80 2678 9001", "dr_anjali_desai.jpg"),
                ("Dr. Sanjay Gupta", "Pediatrician", "Bangalore", 12.9716, 77.5947, "+91 80 4123 4567", "dr_sanjay_gupta.jpg"),
                ("Dr. Meera Iyer", "Pediatrician", "Delhi", 28.6139, 77.2091, "+91 11 2656 7890", "dr_meera_iyer.jpg")
            ]
            
            cursor.executemany('''
                INSERT INTO doctors (name, specialty, location, latitude, longitude, contact, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', sample_doctors)
            print("Inserted sample doctors data")
        
        # Insert sample schemes if table is empty
        cursor.execute("SELECT COUNT(*) FROM schemes")
        if cursor.fetchone()[0] == 0:
            sample_schemes = [
                ("Ayushman Bharat", "Health insurance coverage for poor and vulnerable families", "https://pmjay.gov.in/"),
                ("Janani Shishu Suraksha Karyakram", "Free delivery and C-section services for pregnant women", "https://nhm.gov.in/index1.php?lang=1&level=1&sublinkid=794&lid=168"),
                ("National Health Mission", "Improving health infrastructure in rural and urban areas", "https://nhm.gov.in/")
            ]
            
            cursor.executemany('''
                INSERT INTO schemes (name, description, link)
                VALUES (?, ?, ?)
            ''', sample_schemes)
            print("Inserted sample schemes data")
            
        # Insert a sample admin user if users table is empty
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            from werkzeug.security import generate_password_hash
            admin_password = generate_password_hash("admin123")
            cursor.execute('''
                INSERT INTO users (username, email, password, is_active, is_authenticated, is_anonymous)
                VALUES (?, ?, ?, 1, 1, 0)
            ''', ("admin", "admin@vaidyamitra.com", admin_password))
            print("Created default admin user")
            
        # Commit all changes
        conn.commit()
        print("Successfully inserted sample data")
        return True
        
    except Exception as e:
        print(f"Error inserting sample data: {e}")
        if conn:
            conn.rollback()
        return False

# Initialize database before first request (updated for newer Flask versions)
with app.app_context():
    init_db()

# Health knowledge context
HEALTH_CONTEXT = """
You are Vaidyamitra, an Indian healthcare assistant that provides:
1. General medical information
2. Home remedies when appropriate
3. Ayurvedic advice only when specifically requested
4. Always recommend professional care for serious symptoms
5. Information about Indian government health schemes
6. Responses in the same language as the query (English/Hindi)
"""

# Routes
@app.route('/')
def home():
    try:
        # Test database connection
        conn = get_db_connection()
        conn.execute('SELECT 1')
        conn.close()
        db_status = 'connected'
    except Exception as e:
        db_status = f'error: {str(e)}'
    
    # Check template existence
    try:
        return render_template('index.html', 
                            db_status=db_status,
                            app_name='Vaidyamitra',
                            current_year=datetime.now().year)
    except Exception as e:
        return f"Error rendering template: {str(e)}", 500

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    # Sample services data - in a real app, this would come from a database
    services = [
        {"title": "Online Consultation", "description": "Consult with doctors online from the comfort of your home"},
        {"title": "Medicine Delivery", "description": "Get medicines delivered to your doorstep"},
        {"title": "Lab Tests", "description": "Book lab tests and get reports online"},
        {"title": "Health Packages", "description": "Comprehensive health check-up packages"},
        {"title": "Emergency Services", "description": "24/7 emergency medical assistance"}
    ]
    return render_template('services.html', services=services)

# Offline page route
@app.route('/offline')
def offline():
    return render_template('offline.html')

# Service Worker route
@app.route('/service-worker.js')
def service_worker():
    """
    Serve the service worker file with proper caching headers.
    This enables Progressive Web App (PWA) functionality including offline support.
    """
    response = make_response(send_from_directory('static', 'js/service-worker.js'))
    response.headers['Service-Worker-Allowed'] = '/'
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    return response

@app.route('/manifest.json')
def manifest():
    """
    Serve the web app manifest file.
    Required for PWA installation and defining app behavior when installed.
    """
    response = make_response(send_from_directory('static', 'manifest.json'))
    response.headers['Content-Type'] = 'application/manifest+json; charset=utf-8'
    return response

@app.route('/robots.txt')
def robots():
    """
    Serve the robots.txt file for search engine crawlers.
    Defines which parts of the site should be indexed and crawled.
    """
    response = make_response(send_from_directory('static', 'robots.txt'))
    response.headers['Content-Type'] = 'text/plain; charset=utf-8'
    return response

@app.route('/sitemap.xml')
def sitemap():
    """
    Serve the sitemap.xml for search engines.
    Helps search engines discover and index all important pages on the site.
    """
    response = make_response(send_from_directory('static', 'sitemap.xml'))
    response.headers['Content-Type'] = 'application/xml; charset=utf-8'
    return response

@app.route('/schemes')
def schemes():
    conn = get_db_connection()
    schemes = conn.execute('SELECT * FROM schemes').fetchall()
    conn.close()
    return render_template('schemes.html', schemes=schemes)

@app.route('/doctors')
def doctors():
    try:
        conn = get_db_connection()
        # Check if doctors table is empty
        count = conn.execute('SELECT COUNT(*) FROM doctors').fetchone()[0]
        
        # If no doctors in database, add sample data
        if count == 0:
            sample_doctors = [
                ('Dr. Rajesh Sharma', 'Cardiology', 'Delhi', 28.6139, 77.2090, '+91 98765 43210', 'dr_rajesh.jpg'),
                ('Dr. Priya Patel', 'Dermatology', 'Mumbai', 19.0760, 72.8777, '+91 98765 43211', 'dr_priya.jpg'),
                ('Dr. Amit Kumar', 'Pediatrics', 'Bangalore', 12.9716, 77.5946, '+91 98765 43212', 'dr_amit.jpg'),
                ('Dr. Anjali Desai', 'Ayurveda', 'Delhi', 28.6139, 77.2090, '+91 98765 43213', 'dr_anjali.jpg'),
                ('Dr. Vikram Singh', 'Cardiology', 'Mumbai', 19.0760, 72.8777, '+91 98765 43214', 'dr_vikram.jpg')
            ]
            
            for doc in sample_doctors:
                conn.execute(
                    'INSERT INTO doctors (name, specialty, location, latitude, longitude, contact, image_path) VALUES (?, ?, ?, ?, ?, ?, ?)',
                    doc
                )
            conn.commit()
            
        # Get all doctors
        doctors = conn.execute('''
            SELECT id, name, specialty, location, contact, 
                   COALESCE(image_path, 'default_doctor.jpg') as image 
            FROM doctors
        ''').fetchall()
        
        # Convert Row objects to dictionaries for template
        doctors_list = [dict(row) for row in doctors]
        
        conn.close()
        return render_template('doctors.html', doctors=doctors_list)
        
    except Exception as e:
        app.logger.error(f"Error in doctors route: {str(e)}")
        return render_template('error.html', message="Error loading doctors. Please try again later."), 500

@app.route('/contact')
def contact():
    return render_template('contact.html')

# Chatbot API
@app.route('/ask', methods=['POST'])
def ask():
    data = request.get_json()
    user_message = data.get('message', '')
    lang = data.get('lang', 'en')
    
    try:
        # Prepare messages for OpenAI
        messages = [
            {"role": "system", "content": HEALTH_CONTEXT},
            {"role": "user", "content": user_message}
        ]
        
        # Call OpenAI API (updated to new API format)
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        answer = response.choices[0].message['content']
        
        return jsonify({
            'response': answer,
            'timestamp': datetime.now().strftime("%H:%M")
        })
    
    except Exception as e:
        print(f"Chatbot error: {str(e)}")
        error_msg = "Sorry, I'm experiencing technical difficulties. Please try again later."
        if lang == 'hi':
            error_msg = "क्षमा करें, मैं तकनीकी कठिनाइयों का सामना कर रहा हूँ। कृपया बाद में पुनः प्रयास करें।"
        return jsonify({'response': error_msg, 'timestamp': datetime.now().strftime("%H:%M")})

# Authentication routes
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False
        
        conn = get_db_connection()
        user_data = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user_data and check_password_hash(user_data['password'], password):
            user = User(
                id=user_data['id'],
                username=user_data['username'],
                email=user_data['email'],
                password_hash=user_data['password']
            )
            login_user(user, remember=remember)
            flash('Login successful!', 'success')
            return redirect(url_for('home'))
        else:
            flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('home'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db_connection()
        try:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                (username, email, generate_password_hash(password))
            )
            user_id = cursor.lastrowid
            conn.commit()
            
            # Log the user in after signup
            user = User(
                id=user_id,
                username=username,
                email=email,
                password_hash=generate_password_hash(password)
            )
            login_user(user)
            
            flash('Registration successful!', 'success')
            return redirect(url_for('home'))
            
        except sqlite3.IntegrityError:
            flash('Username or email already exists', 'error')
        finally:
            conn.close()
    
    return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate the distance between two points in kilometers using Haversine formula"""
    from math import radians, sin, cos, sqrt, atan2
    
    # Convert latitude and longitude from degrees to radians
    lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
    
    # Haversine formula
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    radius = 6371  # Earth's radius in kilometers
    
    return radius * c

@app.route('/api/nearby-doctors', methods=['GET'])
def nearby_doctors():
    try:
        # Get user's location from request
        lat = float(request.args.get('lat'))
        lng = float(request.args.get('lng'))
        radius = float(request.args.get('radius', 10))  # Default 10km radius
        
        conn = get_db_connection()
        doctors = conn.execute('SELECT * FROM doctors WHERE latitude IS NOT NULL AND longitude IS NOT NULL').fetchall()
        
        nearby = []
        for doctor in doctors:
            distance = calculate_distance(lat, lng, doctor['latitude'], doctor['longitude'])
            if distance <= radius:
                doctor_dict = dict(doctor)
                doctor_dict['distance'] = round(distance, 2)  # Round to 2 decimal places
                nearby.append(doctor_dict)
        
        # Sort by distance
        nearby = sorted(nearby, key=lambda x: x['distance'])
        
        return jsonify({
            'status': 'success',
            'data': nearby,
            'count': len(nearby)
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 400

# Error handlers
@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('500.html'), 500

# Serve static files with proper caching
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory('static', filename, cache_timeout=3600 if not app.debug else 0)

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(os.path.join(app.instance_path, 'logs'), exist_ok=True)
    os.makedirs(os.path.join(app.static_folder, 'images'), exist_ok=True)
    
    # Initialize database
    with app.app_context():
        init_db()
    
    app.run(debug=True)