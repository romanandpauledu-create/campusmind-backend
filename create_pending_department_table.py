
import sqlite3

conn = sqlite3.connect("campusmind.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS pending_department_circulars
(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    content TEXT,
    department TEXT,
    filename TEXT,
    filetype TEXT
)
""")

conn.commit()

conn.close()

print("Table Created.")