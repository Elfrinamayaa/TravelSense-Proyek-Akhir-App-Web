import sqlite3
import os

# DATABASE CONFIGURATION

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

DATABASE_PATH = os.path.join(
    BASE_DIR,
    "app",
    "database",
    "travelsense.db"
)

# DATABASE CONNECTION

def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn

# CREATE USERS TABLE

def init_db():
    os.makedirs(os.path.dirname(DATABASE_PATH), exist_ok=True)

    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # MIGRASI: tambah kolom "role" untuk database
    # lama yang dibuat sebelum ada fitur admin.
    # Semua akun lama otomatis jadi 'user'.
    
    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "role" not in columns:
        conn.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'user'
        """)
        print("Kolom 'role' ditambahkan ke tabel users.")

    conn.commit()
    conn.close()

# RUN DATABASE


if __name__ == "__main__":
    init_db()
    print("Database TravelSense berhasil dibuat!")