"""
Database connection and utility functions
Now supports Render PostgreSQL using DATABASE_URL
"""
import os
from functools import wraps
from flask import session, redirect, url_for, flash
import pymysql

# Try PostgreSQL if DATABASE_URL exists
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    """Get a database connection."""
    
    if DATABASE_URL:
        # Use PostgreSQL (Render)
        import psycopg2
        conn = psycopg2.connect(DATABASE_URL, sslmode="require")
        return conn
    else:
        # Fallback to local MySQL (for local development)
        connection = pymysql.connect(
            host=os.environ.get('MYSQL_HOST', 'localhost'),
            user=os.environ.get('MYSQL_USER', 'root'),
            password=os.environ.get('MYSQL_PASSWORD', ''),
            database=os.environ.get('MYSQL_DB', 'smartwash_pro'),
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=False
        )
        return connection


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function


def log_activity(user_id, action, module, description='', ip_address=''):
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO logs (user_id, action, module, description, ip_address) 
               VALUES (%s, %s, %s, %s, %s)""",
            (user_id, action, module, description, ip_address)
        )
        conn.commit()
        cursor.close()
        conn.close()
    except Exception as e:
        print(f"Log error: {e}")
