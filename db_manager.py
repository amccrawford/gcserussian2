import sqlite3
import bcrypt
import datetime
import os

DATABASE_FILE = "app.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_FILE)
    conn.row_factory = sqlite3.Row  # This enables column access by name: row['column_name']
    return conn

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table with new columns
    # We use a try/except block to handle migration for existing tables
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            is_approved INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    # Migration: Add columns if they don't exist (for existing DBs)
    try:
        cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'user'")
    except sqlite3.OperationalError:
        pass # Column likely exists

    try:
        cursor.execute("ALTER TABLE users ADD COLUMN is_approved INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass # Column likely exists

    # Create exam_sessions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exam_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            topic TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            image_prompt TEXT,
            total_score INTEGER,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # Create exam_interactions table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS exam_interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER NOT NULL,
            question_index INTEGER NOT NULL,
            question_ru TEXT NOT NULL,
            question_en TEXT NOT NULL,
            response_ru TEXT,
            response_en TEXT,
            score INTEGER,
            feedback TEXT,
            FOREIGN KEY (session_id) REFERENCES exam_sessions (id)
        )
    """)
    
    # Seed Initial Admin
    cursor.execute("SELECT * FROM users WHERE username = ?", ("alexander",))
    if not cursor.fetchone():
        hashed_password = bcrypt.hashpw("magicman43".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, is_approved) VALUES (?, ?, ?, ?)", 
            ("alexander", hashed_password, "admin", 1)
        )
        print("Admin user 'alexander' created.")

    # Seed additional admin user
    cursor.execute("SELECT * FROM users WHERE username = ?", ("admin",))
    if not cursor.fetchone():
        hashed_password = bcrypt.hashpw("magicman43".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute(
            "INSERT INTO users (username, password_hash, role, is_approved) VALUES (?, ?, ?, ?)", 
            ("admin", hashed_password, "admin", 1)
        )
        print("Admin user 'admin' created.")

    conn.commit()
    conn.close()

def register_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        hashed_password = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        # Default role='user', is_approved=0
        cursor.execute("INSERT INTO users (username, password_hash, role, is_approved) VALUES (?, ?, 'user', 0)", (username, hashed_password))
        conn.commit()
        return True, "Registration successful. Please wait for admin approval."
    except sqlite3.IntegrityError:
        return False, "Username already exists."
    finally:
        conn.close()

def authenticate_user(username, password):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password_hash, role, is_approved FROM users WHERE username = ?", (username,))
    user = cursor.fetchone()
    conn.close()

    if user:
        if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
            # Return tuple with extended info
            return user['id'], user['username'], user['role'], user['is_approved']
    return None, None, None, None

def get_user_id_by_username(username):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
    user_id = cursor.fetchone()
    conn.close()
    if user_id:
        return user_id['id']
    return None

# Admin Functions
def get_pending_users():
    conn = get_db_connection()
    cursor = conn.cursor()
    users = cursor.execute("SELECT id, username, created_at FROM users WHERE is_approved = 0").fetchall()
    conn.close()
    return [dict(user) for user in users]

def approve_user(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE users SET is_approved = 1 WHERE id = ?", (user_id,))
        conn.commit()
        return True
    except Exception as e:
        return False
    finally:
        conn.close()

# Placeholder for future exam history functions
def save_exam_session(user_id, topic, image_prompt, total_score, interactions):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            "INSERT INTO exam_sessions (user_id, topic, image_prompt, total_score) VALUES (?, ?, ?, ?)",
            (user_id, topic, image_prompt, total_score)
        )
        session_id = cursor.lastrowid

        for interaction in interactions:
            cursor.execute(
                """
                INSERT INTO exam_interactions (
                    session_id, question_index, question_ru, question_en, 
                    response_ru, response_en, score, feedback
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    session_id, interaction['question_index'], interaction['question_ru'], 
                    interaction['question_en'], interaction['response_ru'], 
                    interaction['response_en'], interaction['score'], interaction['feedback']
                )
            )
        conn.commit()
        return True, "Exam session saved successfully."
    except Exception as e:
        conn.rollback()
        return False, f"Error saving exam session: {e}"
    finally:
        conn.close()

def get_user_history(user_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    sessions = cursor.execute(
        "SELECT id, topic, timestamp, image_prompt, total_score FROM exam_sessions WHERE user_id = ? ORDER BY timestamp DESC",
        (user_id,)
    ).fetchall()

    history = []
    for session in sessions:
        interactions = cursor.execute(
            """
            SELECT question_index, question_ru, question_en, response_ru, 
                   response_en, score, feedback 
            FROM exam_interactions WHERE session_id = ? ORDER BY question_index ASC
            """,
            (session['id'],)
        ).fetchall()
        history.append({
            "session": dict(session),
            "interactions": [dict(interaction) for interaction in interactions]
        })
    
    conn.close()
    return history
