import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv
import bcrypt

load_dotenv()

def get_connection():
    database_url = os.getenv("DATABASE_URL")
    if not database_url:
        raise RuntimeError("DATABASE_URL is missing. Copy .env.example to .env and add your PostgreSQL connection URL.")
    return psycopg.connect(database_url, row_factory=dict_row)

def init_db():
    with get_connection() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id BIGSERIAL PRIMARY KEY,
            username VARCHAR(80) NOT NULL,
            email VARCHAR(255) NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE TABLE IF NOT EXISTS categories (
            id BIGSERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            name VARCHAR(60) NOT NULL,
            UNIQUE(user_id, name)
        );
        CREATE TABLE IF NOT EXISTS memories (
            id BIGSERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title VARCHAR(180) NOT NULL,
            content TEXT NOT NULL,
            category VARCHAR(60) NOT NULL DEFAULT 'Personal',
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
            updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE TABLE IF NOT EXISTS reminders (
            id BIGSERIAL PRIMARY KEY,
            user_id BIGINT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            title VARCHAR(180) NOT NULL,
            details TEXT NOT NULL DEFAULT '',
            reminder_date DATE NOT NULL,
            is_done BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
        CREATE INDEX IF NOT EXISTS idx_memories_user_created ON memories(user_id, created_at DESC);
        CREATE INDEX IF NOT EXISTS idx_reminders_user_date ON reminders(user_id, reminder_date);
        """)

def create_user(username, email, password):
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with get_connection() as conn:
        row = conn.execute(
            "INSERT INTO users(username,email,password_hash) VALUES (%s,%s,%s) RETURNING id,username,email",
            (username,email,hashed)
        ).fetchone()
    return row

def authenticate_user(email, password):
    with get_connection() as conn:
        row = conn.execute("SELECT id,username,email,password_hash FROM users WHERE email=%s", (email,)).fetchone()
    if row and bcrypt.checkpw(password.encode(), row["password_hash"].encode()):
        return {"id": row["id"], "username": row["username"], "email": row["email"]}
    return None

def get_memories(user_id, query=""):
    with get_connection() as conn:
        if query.strip():
            pattern = f"%{query.strip()}%"
            return conn.execute("""SELECT * FROM memories WHERE user_id=%s
                AND (title ILIKE %s OR content ILIKE %s OR category ILIKE %s)
                ORDER BY created_at DESC""", (user_id,pattern,pattern,pattern)).fetchall()
        return conn.execute("SELECT * FROM memories WHERE user_id=%s ORDER BY created_at DESC", (user_id,)).fetchall()

def add_memory(user_id, title, content, category):
    with get_connection() as conn:
        conn.execute("INSERT INTO memories(user_id,title,content,category) VALUES(%s,%s,%s,%s)",
                     (user_id,title,content,category))

def update_memory(user_id, memory_id, title, content, category):
    with get_connection() as conn:
        conn.execute("""UPDATE memories SET title=%s,content=%s,category=%s,updated_at=NOW()
            WHERE id=%s AND user_id=%s""", (title,content,category,memory_id,user_id))

def delete_memory(user_id, memory_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM memories WHERE id=%s AND user_id=%s", (memory_id,user_id))

def get_reminders(user_id):
    with get_connection() as conn:
        return conn.execute("SELECT * FROM reminders WHERE user_id=%s ORDER BY reminder_date ASC, created_at DESC", (user_id,)).fetchall()

def add_reminder(user_id, title, details, reminder_date):
    with get_connection() as conn:
        conn.execute("INSERT INTO reminders(user_id,title,details,reminder_date) VALUES(%s,%s,%s,%s)",
                     (user_id,title,details,reminder_date))

def update_reminder(user_id, reminder_id, is_done):
    with get_connection() as conn:
        conn.execute("UPDATE reminders SET is_done=%s WHERE id=%s AND user_id=%s",
                     (is_done,reminder_id,user_id))

def delete_reminder(user_id, reminder_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM reminders WHERE id=%s AND user_id=%s", (reminder_id,user_id))

def get_categories(user_id):
    with get_connection() as conn:
        rows = conn.execute("SELECT name FROM categories WHERE user_id=%s ORDER BY name", (user_id,)).fetchall()
    names = [r["name"] for r in rows]
    return ["Personal"] + [n for n in names if n.lower() != "personal"]

def add_category(user_id, name):
    with get_connection() as conn:
        conn.execute("INSERT INTO categories(user_id,name) VALUES(%s,%s)", (user_id,name))
