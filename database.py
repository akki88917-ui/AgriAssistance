import os
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db():
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        # Connect to Neon PostgreSQL
        conn = psycopg2.connect(db_url, cursor_factory=RealDictCursor)
        return conn
    else:
        # Fallback to local SQLite for testing
        conn = sqlite3.connect("agriassist.db")
        conn.row_factory = sqlite3.Row
        return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    # Users table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    # Scan history table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS scans (
            id SERIAL PRIMARY KEY,
            user_id INTEGER,
            disease TEXT,
            treatment TEXT,
            date TEXT
        )
    """)
    conn.commit()
    cur.close()
    conn.close()
