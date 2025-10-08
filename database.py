"""
Database Setup and Management
Team Member: Aniruddh Negi (Team Lead)
Responsibilities: Database design, schema, initialization
"""

import sqlite3
from datetime import datetime

DB_FILE = "ayursutra.db"

def init_db():
    """Initialize all database tables"""
    con = sqlite3.connect(DB_FILE)
    cur = con.cursor()
    
    # Users table for authentication
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL CHECK(role IN ('admin','doctor','therapist')),
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );""")
    
    # Insert default admin if none exists
    cur.execute("SELECT COUNT(*) FROM users;")
    if cur.fetchone()[0] == 0:
        cur.execute(
            "INSERT INTO users (username, password, role) VALUES (?, ?, ?);",
            ("admin", "admin123", "admin")
        )
    
    # Patients table with status for archiving
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        phone TEXT,
        email TEXT,
        dosha TEXT,
        address TEXT,
        status TEXT DEFAULT 'Active' CHECK(status IN ('Active','Completed','Inactive')),
        created_at TEXT DEFAULT CURRENT_TIMESTAMP
    );""")
    
    # Appointments/Scheduling table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        therapy_type TEXT NOT NULL,
        appointment_date TEXT NOT NULL,
        appointment_time TEXT NOT NULL,
        duration INTEGER DEFAULT 60,
        status TEXT DEFAULT 'Scheduled' CHECK(status IN ('Scheduled','Completed','Cancelled')),
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(patient_id) REFERENCES patients(id)
    );""")
    
    # Progress tracking table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS progress_notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        session_date TEXT NOT NULL,
        therapy_type TEXT,
        progress_note TEXT NOT NULL,
        rating INTEGER CHECK(rating BETWEEN 1 AND 5),
        created_by TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(patient_id) REFERENCES patients(id)
    );""")
    
    # Billing table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        bill_date TEXT NOT NULL,
        amount REAL NOT NULL,
        tax_amount REAL DEFAULT 0,
        total_amount REAL NOT NULL,
        status TEXT DEFAULT 'Pending' CHECK(status IN ('Pending','Paid','Overdue','Cancelled')),
        payment_method TEXT,
        notes TEXT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(patient_id) REFERENCES patients(id)
    );""")
    
    # Inventory table
    cur.execute("""
    CREATE TABLE IF NOT EXISTS inventory (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        item_name TEXT NOT NULL,
        category TEXT,
        current_stock REAL NOT NULL DEFAULT 0,
        unit TEXT NOT NULL,
        min_stock_level REAL NOT NULL DEFAULT 0,
        cost_per_unit REAL DEFAULT 0,
        supplier TEXT,
        last_updated TEXT DEFAULT CURRENT_TIMESTAMP
    );""")
    
    con.commit()
    con.close()
    print("Database initialized successfully!")

def get_connection():
    """Get database connection"""
    return sqlite3.connect(DB_FILE)

def execute_query(query, params=None):
    """Execute a query and return results"""
    con = get_connection()
    cur = con.cursor()
    if params:
        result = cur.execute(query, params).fetchall()
    else:
        result = cur.execute(query).fetchall()
    con.close()
    return result

def execute_update(query, params=None):
    """Execute an update/insert query"""
    con = get_connection()
    cur = con.cursor()
    if params:
        cur.execute(query, params)
    else:
        cur.execute(query)
    con.commit()
    con.close()
