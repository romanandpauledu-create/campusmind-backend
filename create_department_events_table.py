
import sqlite3

conn = sqlite3.connect("campusmind.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS department_events
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    description TEXT,
    event_date TEXT,
    department TEXT,
    venue TEXT,
    remarks TEXT,
    filename TEXT,
    filetype TEXT,
    content TEXT,
    uploaded_by TEXT
)
""")

conn.commit()

conn.close()

print("department_events table created.")