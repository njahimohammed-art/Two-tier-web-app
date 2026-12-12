import os
import time
import logging
import pymysql
from flask import Flask, render_template, jsonify
from datetime import date, datetime

app = Flask(__name__)
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@app.route('/hello')
def hello():
    return "Hello from Jenkins!"


@app.route('/date')
def show_date():
    return f"Today's date: {date.today()}"

@app.route('/time')
def show_time():
    return f"Current time: {datetime.now().strftime('%H:%M:%S')}"

# ── Database settings (read from environment variables) ──
DB_CONFIG = {
    'host':     os.getenv('DB_HOST', 'localhost'),
    'port':     int(os.getenv('DB_PORT', 3306)),
    'user':     os.getenv('DB_USER', 'appuser'),
    'password': os.getenv('DB_PASSWORD', 'apppass'),
    'database': os.getenv('DB_NAME', 'myapp'),
    'charset':  'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor,
}

def get_db_connection(retries=10, delay=3):
    """Connect to the database, retrying if it is not ready yet"""
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            conn = pymysql.connect(**DB_CONFIG)
            logger.info(f"✅ Connected to DB on attempt {attempt}")
            return conn
        except pymysql.MySQLError as e:
            last_error = e
            logger.warning(f"⏳ DB not ready ({attempt}/{retries}): {e}")
            time.sleep(delay)
    raise RuntimeError(f"❌ Could not connect to DB: {last_error}")

def init_db():
    """Create the table if it does not exist (extra safeguard)"""
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS page_visits (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
        conn.commit()
        logger.info("✅ Table ready")
    finally:
        conn.close()

# ── Home page ──
@app.route('/')
def index():
    conn = get_db_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute("INSERT INTO page_visits () VALUES ()")
            conn.commit()
            cursor.execute("SELECT COUNT(*) AS total FROM page_visits")
            total = cursor.fetchone()['total']
    finally:
        conn.close()
    return render_template('index.html', total=total)

# ── Health Check ──
@app.route('/health')
def health():
    try:
        conn = get_db_connection(retries=1, delay=0)
        conn.close()
        return jsonify(status='ok', database='connected'), 200
    except Exception as e:
        return jsonify(status='error', database='disconnected', message=str(e)), 500

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000)