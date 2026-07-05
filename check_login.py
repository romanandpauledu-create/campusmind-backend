
import sqlite3

conn = sqlite3.connect("campusmind.db")
cursor = conn.cursor()

print("\nEXECUTIVES")
try:
    cursor.execute("SELECT userid,password,role,name FROM executives")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(e)

print("\nSTAFF USERS")
try:
    cursor.execute("SELECT userid,password,role,department FROM staff_users")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(e)

print("\nSTUDENTS")
try:
    cursor.execute("SELECT regno,name FROM students LIMIT 5")
    for row in cursor.fetchall():
        print(row)
except Exception as e:
    print(e)

conn.close()