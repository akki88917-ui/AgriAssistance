import os
import sqlite3
import psycopg2
from psycopg2.extras import RealDictCursor

def get_db():
    db_url = os.environ.get("DATABASE_URL")
    if db_url:
        # Use Neon PostgreSQL in production
        conn = psycopg2.connect(db_url, cursor_factory=RealDictCursor)
        return conn
    else:
        # Use SQLite for local testing
        conn = sqlite3.connect("agriassist.db")
        conn.row_factory = sqlite3.Row
        return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    
    # Check if we are using Postgres or SQLite to use the right syntax
    is_postgres = os.environ.get("DATABASE_URL") is not None
    
    # Define SQL based on database type
    if is_postgres:
        user_sql = """CREATE TABLE IF NOT EXISTS users (id SERIAL PRIMARY KEY, name TEXT, email TEXT UNIQUE, password TEXT)"""
        scan_sql = """CREATE TABLE IF NOT EXISTS scans (id SERIAL PRIMARY KEY, user_id INTEGER, disease TEXT, treatment TEXT, date TEXT)"""
    else:
        user_sql = """CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, email TEXT UNIQUE, password TEXT)"""
        scan_sql = """CREATE TABLE IF NOT EXISTS scans (id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, disease TEXT, treatment TEXT, date TEXT)"""
    
    cur.execute(user_sql)
    cur.execute(scan_sql)
    conn.commit()
    cur.close()
    conn.close()
