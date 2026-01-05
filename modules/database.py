import sqlite3
import datetime
import os

DB_PATH = os.path.join("data", "books.db")

def get_connection():
    """Establishes a connection to the SQLite database."""
    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn

def init_db():
    """Initializes the database with required tables."""
    conn = get_connection()
    cursor = conn.cursor()
    
    # Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Books Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            author TEXT,
            content TEXT NOT NULL,
            upload_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)
    
    # Summaries Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS summaries (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            book_id INTEGER NOT NULL,
            summary_text TEXT NOT NULL,
            model_used TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (book_id) REFERENCES books (id)
        )
    """)
    
    conn.commit()
    conn.close()

# --- User Operations ---
def add_user(username, password_hash, role='user'):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)", 
                       (username, password_hash, role))
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()

def get_user_by_username(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()
    return user

# --- Book Operations ---
def save_book(user_id, title, author, content):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO books (user_id, title, author, content) VALUES (?, ?, ?, ?)", 
                   (user_id, title, author, content))
    book_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return book_id

def get_user_books(user_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE user_id = ? ORDER BY upload_date DESC", (user_id,))
    books = cursor.fetchall()
    conn.close()
    return books

def get_book_by_id(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
    book = cursor.fetchone()
    conn.close()
    return book

# --- Summary Operations ---
def save_summary(book_id, summary_text, model_used):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO summaries (book_id, summary_text, model_used) VALUES (?, ?, ?)", 
                   (book_id, summary_text, model_used))
    summary_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return summary_id

def get_summary_for_book(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM summaries WHERE book_id = ? ORDER BY created_at DESC LIMIT 1", (book_id,))
    summary = cursor.fetchone()
    conn.close()
    return summary

def delete_book(book_id):
    conn = get_connection()
    cursor = conn.cursor()
    # Delete associated summaries first (optional if using CASCADE, but good for safety)
    cursor.execute("DELETE FROM summaries WHERE book_id = ?", (book_id,))
    cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))
    conn.commit()
    conn.close()

def search_books(user_id, query):
    conn = get_connection()
    cursor = conn.cursor()
    search_term = f"%{query}%"
    cursor.execute("""
        SELECT * FROM books 
        WHERE user_id = ? AND (title LIKE ? OR author LIKE ?)
        ORDER BY upload_date DESC
    """, (user_id, search_term, search_term))
    books = cursor.fetchall()
    conn.close()
    return books
