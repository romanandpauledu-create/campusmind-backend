
import sqlite3

conn = sqlite3.connect("campusmind.db")
cursor = conn.cursor()

# Executives
for column in [
    "name TEXT",
    "designation TEXT",
    "email TEXT",
    "photo TEXT"
]:
    try:
        cursor.execute(f"ALTER TABLE executives ADD COLUMN {column}")
    except sqlite3.OperationalError:
        pass  # Column already exists

# Staff
for column in [
    "name TEXT",
    "designation TEXT",
    "email TEXT",
    "photo TEXT"
]:
    try:
        cursor.execute(f"ALTER TABLE staff_users ADD COLUMN {column}")
    except sqlite3.OperationalError:
        pass  # Column already exists

conn.commit()
conn.close()

print("Database updated successfully.")