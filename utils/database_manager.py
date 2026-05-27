import sqlite3
import os
import logging

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assistant.db')

def get_db_connection():
    """Create a database connection and return it."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database tables if they do not exist."""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # User profile table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_profile (
                user_id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT,
                phone TEXT
            )
        ''')
        
        # Chat history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                role TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Reminders table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reminders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                content TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("SQLite Database initialized successfully.")
    except Exception as e:
        logger.error(f"Error initializing SQLite Database: {e}")

# Database helper functions
def save_profile(user_id, name, email, phone):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO user_profile (user_id, name, email, phone)
            VALUES (?, ?, ?, ?)
        ''', (user_id, name, email, phone))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error saving profile: {e}")
        return False

def get_profile(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM user_profile WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return dict(row)
        return None
    except Exception as e:
        logger.error(f"Error getting profile: {e}")
        return None

def add_chat_message(user_id, role, content):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chat_history (user_id, role, content)
            VALUES (?, ?, ?)
        ''', (user_id, role, content))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error adding chat message: {e}")
        return False

def get_chat_history(user_id, limit=20):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT role, content FROM chat_history 
            WHERE user_id = ? 
            ORDER BY id ASC 
            LIMIT ?
        ''', (user_id, limit))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        return []

def clear_chat_history(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM chat_history WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error clearing chat history: {e}")
        return False

def add_reminder(user_id, content):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO reminders (user_id, content)
            VALUES (?, ?)
        ''', (user_id, content))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error adding reminder: {e}")
        return False

def get_reminders(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT content FROM reminders WHERE user_id = ? ORDER BY id DESC', (user_id,))
        rows = cursor.fetchall()
        conn.close()
        return [row['content'] for row in rows]
    except Exception as e:
        logger.error(f"Error getting reminders: {e}")
        return []

def clear_reminders(user_id):
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM reminders WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error clearing reminders: {e}")
        return False

# Initialize on import
init_db()
