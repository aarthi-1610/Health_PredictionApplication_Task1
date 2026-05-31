# database.py
import sqlite3
import pandas as pd
import hashlib

DB_PATH = "patients.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT    NOT NULL,
            username TEXT    NOT NULL UNIQUE,
            password TEXT    NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name     TEXT NOT NULL,
            date_of_birth TEXT NOT NULL,
            email         TEXT NOT NULL,
            glucose       REAL NOT NULL,
            haemoglobin   REAL NOT NULL,
            cholesterol   REAL NOT NULL,
            remarks       TEXT
        )
    """)

    conn.commit()
    conn.close()

# ── AUTH ──
def register_user(name: str, username: str, password: str) -> tuple[bool, str]:
    """Register new user. Returns (success, message)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, username, password) VALUES (?, ?, ?)",
            (name.strip(), username.strip().lower(), hash_password(password))
        )
        conn.commit()
        conn.close()
        return True, "Account created successfully!"
    except sqlite3.IntegrityError:
        return False, "Username already exists. Please choose another."

def verify_login(username: str, password: str):
    """Returns user dict or None."""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT id, name, username FROM users WHERE username=? AND password=?",
        (username.strip().lower(), hash_password(password))
    )
    row = cursor.fetchone()
    conn.close()
    if row:
        return {"id": row[0], "name": row[1], "username": row[2]}
    return None

# ── PATIENTS CRUD ──
def add_patient(full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, remarks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO patients (full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, remarks)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (full_name, date_of_birth, email, glucose, haemoglobin, cholesterol, remarks))
    conn.commit()
    conn.close()

def get_all_patients():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM patients ORDER BY id DESC", conn)
    conn.close()
    return df

def get_patient_by_id(patient_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM patients WHERE id = ?", (patient_id,))
    row = cursor.fetchone()
    conn.close()
    if row:
        cols = ["id","full_name","date_of_birth","email",
                "glucose","haemoglobin","cholesterol","remarks"]
        return dict(zip(cols, row))
    return None

def update_patient(patient_id, full_name, date_of_birth, email,
                   glucose, haemoglobin, cholesterol, remarks):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE patients
        SET full_name=?, date_of_birth=?, email=?, glucose=?,
            haemoglobin=?, cholesterol=?, remarks=?
        WHERE id=?
    """, (full_name, date_of_birth, email, glucose,
          haemoglobin, cholesterol, remarks, patient_id))
    conn.commit()
    conn.close()

def delete_patient(patient_id: int):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()