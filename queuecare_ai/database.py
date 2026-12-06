import sqlite3
from pathlib import Path
from datetime import datetime, timedelta

DB_PATH = Path(__file__).with_name("queuecare.db")

def connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("""
        CREATE TABLE IF NOT EXISTS doctors(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            specialty TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Available'
        )""")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS patients(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            specialty TEXT NOT NULL,
            urgency TEXT NOT NULL,
            notes TEXT,
            status TEXT NOT NULL DEFAULT 'Waiting',
            doctor_id INTEGER,
            created_at TEXT NOT NULL,
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        )""")

def seed_doctors():
    defaults = [
        ("Aarav Mehta","General Medicine"),
        ("Diya Rao","Cardiology"),
        ("Kabir Shah","Orthopedics"),
        ("Ananya Iyer","Pediatrics"),
        ("Rohan Das","Dermatology"),
        ("Meera Nair","Neurology")
    ]
    with connect() as conn:
        count = conn.execute("SELECT COUNT(*) FROM doctors").fetchone()[0]
        if count == 0:
            conn.executemany("INSERT INTO doctors(name,specialty,status) VALUES(?,?,'Available')", defaults)

def add_patient(name, age, specialty, urgency, notes=""):
    with connect() as conn:
        conn.execute(
            "INSERT INTO patients(name,age,specialty,urgency,notes,status,created_at) VALUES(?,?,?,?,?,'Waiting',?)",
            (name, age, specialty, urgency, notes, datetime.now().isoformat(timespec="seconds"))
        )

def get_patients():
    with connect() as conn:
        rows = conn.execute("""
        SELECT p.*, d.name AS doctor_name
        FROM patients p LEFT JOIN doctors d ON p.doctor_id=d.id
        ORDER BY p.id DESC
        """).fetchall()
        return [dict(r) for r in rows]

def get_doctors():
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()]

def update_patient(patient_id, status):
    with connect() as conn:
        row = conn.execute("SELECT doctor_id FROM patients WHERE id=?", (patient_id,)).fetchone()
        conn.execute("UPDATE patients SET status=? WHERE id=?", (status, patient_id))
        if row and row["doctor_id"] is not None:
            if status == "In Consultation":
                conn.execute("UPDATE doctors SET status='Busy' WHERE id=?", (row["doctor_id"],))
            elif status == "Completed":
                conn.execute("UPDATE doctors SET status='Available' WHERE id=?", (row["doctor_id"],))

def update_doctor(doctor_id, status):
    with connect() as conn:
        conn.execute("UPDATE doctors SET status=? WHERE id=?", (status, doctor_id))

def assign_doctor(patient_id, doctor_id):
    with connect() as conn:
        conn.execute("UPDATE patients SET doctor_id=?, status='Assigned' WHERE id=? AND status='Waiting'", (doctor_id, patient_id))

def load_demo_patients():
    with connect() as conn:
        existing = conn.execute("SELECT COUNT(*) FROM patients").fetchone()[0]
        if existing:
            return
    now = datetime.now()
    demo = [
        ("Demo Patient A",34,"General Medicine","Routine","Demo record",now-timedelta(minutes=32)),
        ("Demo Patient B",52,"Cardiology","High","Demo record",now-timedelta(minutes=8)),
        ("Demo Patient C",12,"Pediatrics","Moderate","Demo record",now-timedelta(minutes=19)),
        ("Demo Patient D",27,"Orthopedics","Routine","Demo record",now-timedelta(minutes=51)),
    ]
    with connect() as conn:
        conn.executemany(
            "INSERT INTO patients(name,age,specialty,urgency,notes,status,created_at) VALUES(?,?,?,?,?,'Waiting',?)",
            [(n,a,s,u,note,created.isoformat(timespec="seconds")) for n,a,s,u,note,created in demo]
        )
