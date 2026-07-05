
import sqlite3

conn = sqlite3.connect("campusmind.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS exam_circulars
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT,
    filename TEXT,
    filetype TEXT,
    uploaded_by TEXT
)
""")

conn.commit()

conn.close()

print("exam_circulars table created.")