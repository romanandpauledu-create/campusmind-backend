
import sqlite3

conn = sqlite3.connect("campusmind.db")
cursor = conn.cursor()

# CEO
cursor.execute("""
UPDATE executives
SET name=?,
    designation=?,
    email=?,
    photo=?
WHERE userid=?
""", (
    "Dr. Leo Muthu",
    "Chief Executive Officer",
    "ceo@campusmind.ai",
    "ceo.jpg",
    "CEO001"
))

# Principal
cursor.execute("""
UPDATE executives
SET name=?,
    designation=?,
    email=?,
    photo=?
WHERE userid=?
""", (
    "Dr. Meera Subramanian",
    "Principal",
    "principal@campusmind.ai",
    "principal.jpg",
    "PRN001"
))

# COE
cursor.execute("""
UPDATE executives
SET name=?,
    designation=?,
    email=?,
    photo=?
WHERE userid=?
""", (
    "Dr. Rahul Nair",
    "Controller of Examinations",
    "coe@campusmind.ai",
    "coe.jpg",
    "COE001"
))

conn.commit()
conn.close()

print("Executive data updated successfully.")