
from flask import Flask, render_template, request, redirect, send_from_directory, jsonify, Response
import sqlite3
from datetime import date
import os
import PyPDF2
import pytesseract
pytesseract.pytesseract.tesseract_cmd = r"D:\CampusMindAI\tesseract.exe"
from PIL import Image
from groq import Groq
from pypdf import PdfReader
import os
import pandas as pd
from docx import Document
from flask_cors import CORS
from flask import send_from_directory

from collections import defaultdict
from google import genai
from datetime import datetime, timedelta
import re

import os

client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY")
)
chat_history = defaultdict(list)

app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['PROFILE_FOLDER'] = 'uploads/profile_photos'
userid = ""
department = ""
year = ""
current_section = ""
current_bus_no = ""
current_executive = ""
current_role = ""
current_staff_role = ""
current_staff_department = ""
user_context = {}

def init_db():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    # Circulars Table
    

    # Personal Notices Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS circulars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            department TEXT,
            year TEXT,
            section TEXT,
            bus_no TEXT,
            audience TEXT,
            expiry_date TEXT
        )
    ''')

    # Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            regno TEXT PRIMARY KEY,
            name TEXT,
            department TEXT,
            year TEXT,
            section TEXT,
            degree TEXT,
            bus_no TEXT,
            email TEXT,
            photo TEXT
        )
    ''')

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS knowledge_base(

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            filename TEXT,

            filetype TEXT,

            uploaded_by TEXT,

            department TEXT,

            content TEXT

        )
        """)
    # Executives Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS executives (
            userid TEXT PRIMARY KEY,
            password TEXT,
            role TEXT
        )
    ''')

    # Staff Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS staff_users (
            userid TEXT PRIMARY KEY,
            password TEXT,
            role TEXT,
            department TEXT
        )
    ''')
    
    # Pending Circulars Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pending_circulars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            department TEXT,
            year TEXT,
            expiry_date TEXT,
            created_by TEXT
        )
    ''')

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT
        )
        """
    )

    # Department Circulars
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS department_circulars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            content TEXT,
            department TEXT
        )
    ''')

    # Bus Information
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS buses (
            bus_no TEXT PRIMARY KEY,
            route_name TEXT,
            alternative_bus TEXT,
            note TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bus_status (
            bus_no TEXT PRIMARY KEY,
            status TEXT
        )
    ''')

        # PDF Circulars Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pdf_circulars (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT,
            content TEXT
        )
    ''')

    cursor.execute("""
        INSERT OR IGNORE INTO students
        (
            regno,
            name,
            department,
            year,
            section,
            degree,
            bus_no,
            email,
            photo
        )
        VALUES
        (
            '24CS001',
            'Akash',
            'CSE',
            'I',
            'A',
            'BE',
            '114',
            'akash@gmail.com',
            ''
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO executives
            (userid, password, role)
            VALUES
            ('CEO001','1234','CEO')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO executives
            (userid, password, role)
            VALUES
            ('PRN001','1234','PRINCIPAL')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO executives
            (userid, password, role)
            VALUES
            ('COE001','1234','COE')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO staff_users
        (userid, password, role, department)
        VALUES
        ('HODCSE01','1234','HOD','CSE')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO staff_users
        (userid, password, role, department)
        VALUES
        ('STAFFCSE01','1234','STAFF','CSE')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO buses
        (bus_no, route_name, alternative_bus, note)
        VALUES
        (
        '114',
        'Iyyappanthangal',
        '166',
        '166 can be used till Kundrathur'
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO buses
        (bus_no, route_name, alternative_bus, note)
        VALUES
        (
        '166',
        'Kundrathur',
        '114',
        '114 covers the full route'
        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO bus_status
        (bus_no, status)
        VALUES
        ('114','CANCELLED')
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO bus_status
        (bus_no, status)
        VALUES
        ('166','RUNNING')
    """)

    # Timetable Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS timetables (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            department TEXT,
            year TEXT,
            title TEXT,
            content TEXT
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS personal_notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            regno TEXT,
            message TEXT
        )
    ''')

    conn.commit()

    conn.close()
init_db()

# Home Page
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/executive-login', methods=['GET', 'POST'])
def executive_login():

    if request.method == 'POST':

        userid = request.form['userid']
        password = request.form['password']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT role
            FROM executives
            WHERE userid=?
            AND password=?
            """,
            (userid, password)
        )

        row = cursor.fetchone()

        conn.close()

        if row:

            global current_executive
            global current_role

            current_executive = userid
            current_role = row[0]

            return redirect(
                '/executive-dashboard/' + current_role
            )

        return "Invalid Executive Login"

    return render_template(
        'executive_login.html'
    )

# Staff Login
@app.route('/staff-login', methods=['GET', 'POST'])
def staff_login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT role, department
            FROM staff_users
            WHERE userid=?
            AND password=?
            """,
            (username, password)
        )

        row = cursor.fetchone()

        conn.close()

        if row:

            global current_staff_role
            global current_staff_department

            current_staff_role = row[0]
            current_staff_department = row[1]

            return redirect('/staff-dashboard')

        return "Invalid Staff Login"

    return render_template('staff_login.html')


# Student Login
@app.route('/student-login', methods=['GET', 'POST'])
def student_login():

    if request.method == 'POST':

        regno = request.form['regno']
        password = request.form['password']

        if regno == "24CS001" and password == "1234":

            global userid
            global department
            global year
            global current_section
            global current_bus_no

            userid = regno
            department = "CSE"
            year = "I"

            current_section = "A"
            current_bus_no = "114"

            return redirect('/student-dashboard')

        return "Invalid Student Login"

    return render_template('student_login.html')


# Dashboards

@app.route('/executive-dashboard/<role>')
def executive_dashboard(role):

    return render_template(
        'executive_dashboard.html',
        role=role
    )

@app.route('/staff-dashboard')
def staff_dashboard():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM circulars")
    circular_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM students")
    student_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM personal_notices")
    notice_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'staff_dashboard.html',
        circular_count=circular_count,
        student_count=student_count,
        notice_count=notice_count,
        staff_role=current_staff_role,
        department=current_staff_department
    )


@app.route('/student-dashboard')
def student_dashboard():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM circulars
        WHERE
        (department=? OR department='ALL')
        AND
        (year=? OR year='ALL')
        AND audience='ALL'
        """,
        (department, year)
    )

    circular_count = cursor.fetchone()[0]

    cursor.execute(
        """
        SELECT COUNT(*)
        FROM personal_notices
        WHERE regno=?
        """,
        (userid,)
    )

    notice_count = cursor.fetchone()[0]

    conn.close()

    return render_template(
        'student_dashboard.html',
        circular_count=circular_count,
        notice_count=notice_count
    )

@app.route('/upload-circular', methods=['GET', 'POST'])
def upload_circular():

    if request.method == 'POST':

        title = request.form['title']
        department = request.form['department']
        year = request.form['year']
        section = request.form['section']
        bus_no = request.form['bus_no']
        audience = request.form['audience']
        expiry_date = request.form['expiry_date']
        content = request.form['content']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        if current_role == "CEO":

            cursor.execute(
                """
                INSERT INTO circulars
                (
                    title,
                    content,
                    department,
                    year,
                    section,
                    bus_no,
                    audience,
                    expiry_date
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    content,
                    department,
                    year,
                    section,
                    bus_no,
                    audience,
                    expiry_date
                )
            )

        else:

            cursor.execute(
                """
                INSERT INTO pending_circulars
                (
                    title,
                    content,
                    department,
                    year,
                    expiry_date,
                    created_by
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    title,
                    content,
                    department,
                    year,
                    expiry_date,
                    current_role
                 )
            )
    


        conn.commit()
        conn.close()

        if current_role == "CEO":

            return "Circular Published Successfully"

        else:

            return "Circular Sent For Principal Approval"
            
    return render_template('upload_circular.html')

@app.route('/view-circulars')
def view_circulars():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
       SELECT
        title,
        content,
        department,
        year,
        expiry_date
        FROM circulars
        WHERE
        (department=? OR department='ALL')
        AND
        (year=? OR year='ALL')
        AND
        (section=? OR section='ALL')
        AND
        (bus_no=? OR bus_no='ALL')
        AND audience='ALL'
        """,
        (
        department,
        year,
        current_section,
        current_bus_no
        )
        )
    circulars = cursor.fetchall()

    conn.close()

    formatted_circulars = []

    for row in circulars:

        if True:

            formatted_circulars.append({
                "title": row[0],
                "content": row[1],
                "department": row[2],
                "year": row[3],
                "expiry_date": row[4]
            })

    return render_template(
        'view_circulars.html',
        circulars=formatted_circulars
    )

@app.route('/send-notice', methods=['GET', 'POST'])
def send_notice():

    if request.method == 'POST':

        regno = request.form['regno']
        message = request.form['message']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO personal_notices (regno, message) VALUES (?, ?)",
            (regno, message)
        )

        conn.commit()

        conn.close()

        return "Personal Notice Sent Successfully"

    return render_template('send_notice.html')

@app.route('/my-notices')
def my_notices():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        "SELECT message FROM personal_notices WHERE regno=?",
        (userid,)
    )

    rows = cursor.fetchall()

    conn.close()

    notices = []

    for row in rows:
        notices.append(row[0])

    return render_template(
        'my_notices.html',
        notices=notices
    )

@app.route('/missed-info')
def missed_info():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    # Circular Titles
    cursor.execute("SELECT title FROM circulars")

    circular_rows = cursor.fetchall()

    circulars = []

    for row in circular_rows:
        circulars.append(row[0])

    # Personal Notices
    cursor.execute(
        "SELECT message FROM personal_notices WHERE regno=?",
        (userid,)
    )

    notice_rows = cursor.fetchall()

    notices = []

    for row in notice_rows:
        notices.append(row[0])

    conn.close()

    return render_template(
        'missed_info.html',
        circulars=circulars,
        notices=notices
    )

def test_gemini():

    response = client.models.generate_content(

        model="gemini-2.5-flash",

        contents="Say Hello from Gemini."

    )

    print(response.text)

def clean_question(question):
    question = question.lower().strip()

    ignore = {
        "the","is","are","was","were","a","an","of","for",
        "to","and","or","in","on","at","my","our","can",
        "could","please","tell","show","give","about",
        "today","tomorrow","yesterday","me","i","we","you",
        "kindly","any","there","have","has","had","do","does",
        "did","want","need"
    }

    words = []

    for word in question.split():

        word = word.strip(".,?!()[]{}")

        if len(word) > 2 and word not in ignore:

            words.append(word)

    return words

def detect_intent(question):

    q = question.lower()

    intents = {

        "exam":[
            "exam","ia","ia1","ia2","internal",
            "assessment","cat","semester","test"
        ],

        "timetable":[
            "timetable","time table","class",
            "period","schedule","routine"
        ],

        "event":[
            "event","workshop","seminar",
            "conference","symposium","hackathon",
            "ieee","csi","club","fest"
        ],

        "bus":[
            "bus","transport","route",
            "pickup","drop"
        ],

        "notice":[
            "notice","circular","announcement"
        ],

        "faculty":[
            "faculty","staff","teacher",
            "professor","hod","mentor"
        ],

        "hostel":[
            "hostel","mess","room"
        ],

        "placement":[
            "placement","company","internship",
            "package","salary","offer"
        ]
    }

    for intent, words in intents.items():

        for word in words:

            if word in q:

                return intent

    return "general"

def detect_department_year(question, user_department, user_year):

    q = question.lower()

    departments = {
        "it":"IT",
        "information technology":"IT",
        "cse":"CSE",
        "computer science":"CSE",
        "ece":"ECE",
        "eee":"EEE",
        "mech":"MECH",
        "mechanical":"MECH",
        "civil":"CIVIL",
        "aids":"AIDS",
        "ai":"AIDS",
        "mba":"MBA"
    }

    years = {
        "1st":"1",
        "first":"1",
        "2nd":"2",
        "second":"2",
        "3rd":"3",
        "third":"3",
        "4th":"4",
        "fourth":"4"
    }

    department = user_department
    year = user_year

    for key, value in departments.items():

        if key in q:

            department = value

    for key, value in years.items():

        if key in q:

            year = value

    return department, year

def search_database(cursor, intent):

    if intent == "exam":

        cursor.execute("""
            SELECT title, content
            FROM exam_circulars
            ORDER BY id DESC
        """)

    elif intent == "event":

        cursor.execute("""
            SELECT title, description AS content
            FROM events
            ORDER BY id DESC
        """)

    elif intent == "timetable":

        cursor.execute("""
            SELECT title, content
            FROM timetables
            ORDER BY id DESC
        """)

    elif intent == "bus":

        cursor.execute("""
            SELECT bus_no AS title,
                   route_name AS content
            FROM buses
        """)

    elif intent == "faculty":

        cursor.execute("""
            SELECT name AS title,
                   designation AS content
            FROM staff_users
        """)

    elif intent == "notice":

        cursor.execute("""
            SELECT title, content
            FROM circulars
            ORDER BY id DESC
        """)

    elif intent == "placement":

        cursor.execute("""
            SELECT title, content
            FROM knowledge_base
            WHERE content LIKE '%placement%'
        """)

    else:

        cursor.execute("""

            SELECT title, content
            FROM circulars

            UNION ALL

            SELECT '' AS title,
                   content
            FROM knowledge_base

        """)

    return cursor.fetchall()

def find_best_match(records, keywords):

    best_record = None
    best_score = 0

    for row in records:

        title = str(row["title"]).lower() if row["title"] else ""
        content = str(row["content"]).lower() if row["content"] else ""

        text = title + " " + content

        score = 0

        for word in keywords:

            if word in text:
                score += 1

        if score > best_score:
            best_score = score
            best_record = row

    return best_record

def remember_context(userid, intent, question):

    if userid not in user_context:

        user_context[userid] = {}

    user_context[userid]["intent"] = intent

    user_context[userid]["question"] = question

def get_previous_intent(userid):

    if userid not in user_context:

        return None

    return user_context[userid].get("intent")

def get_ai_answer(
    question,
    userid,
    role,
    department,
    year
):

    conn = sqlite3.connect("campusmind.db")

    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    keywords = clean_question(question)

    intent = detect_intent(question)

    department, year = detect_department_year(
    question,
    department,
    year
    )

    previous_intent = get_previous_intent(userid)

    if intent == "general" and previous_intent:

        intent = previous_intent

    remember_context(userid, intent, question)

    records = search_database(cursor, intent)

    result = find_best_match(records, keywords)

    conn.close()

    if result is None:

        return """
# 🎓 CampusMind AI

Sorry, I couldn't find any matching information.

You can ask me about

• Circulars
• Timetable
• Events
• Examinations
• Faculty
• Placements
• Bus
• Hostel
• Departments
"""

    answer = "# 🎓 CampusMind AI\n\n"

    if result["title"]:

        answer += f"## {result['title']}\n\n"

    answer += result["content"]

    answer += "\n\n---\n"

    answer += "💬 Need more details? Ask another college-related question."

    return answer



@app.route("/api/ask-ai", methods=["POST"])
def api_ask_ai():

    data = request.get_json()

    question = data.get("question", "")
    userid = data.get("userid", "")
    role = data.get("role", "")
    department = data.get("department", "")
    year = data.get("year", "")

    answer = get_ai_answer(

        question=question,
        userid=userid,
        role=role,
        department=department,
        year=year

    )

    return jsonify({

        "success": True,
        "answer": answer

    })

@app.route('/my-profile')
def my_profile():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM students WHERE regno=?",
        (userid,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template(
        'my_profile.html',
        student=student
    )

@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    if request.method == 'POST':

        email = request.form['email']

        cursor.execute(
            """
            UPDATE students
            SET email=?
            WHERE regno=?
            """,
            (email, userid)
        )

        conn.commit()

        conn.close()

        return redirect('/my-profile')

    cursor.execute(
        "SELECT * FROM students WHERE regno=?",
        (userid,)
    )

    student = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_profile.html',
        student=student
    )

@app.route('/upload-photo', methods=['GET', 'POST'])
def upload_photo():

    if request.method == 'POST':

        file = request.files['photo']

        if file:

            filename = userid + ".jpg"

            filepath = os.path.join(
                app.config['PROFILE_FOLDER'],
                filename
            )

            file.save(filepath)

            conn = sqlite3.connect('campusmind.db')

            cursor = conn.cursor()

            cursor.execute(
                """
                UPDATE students
                SET photo=?
                WHERE regno=?
                """,
                (filename, userid)
            )

            conn.commit()

            conn.close()

            return redirect('/my-profile')

    return render_template('upload_photo.html')

@app.route('/profile-photo/<filename>')
def profile_photo(filename):

    return send_from_directory(
        app.config['PROFILE_FOLDER'],
        filename
    )

@app.route('/student-search', methods=['GET', 'POST'])
def student_search():

    student = None

    if request.method == 'POST':

        regno = request.form['regno']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM students WHERE regno=?",
            (regno,)
        )

        student = cursor.fetchone()

        conn.close()

    return render_template(
        'student_search.html',
        student=student
    )

@app.route('/manage-circulars', methods=['GET', 'POST'])
def manage_circulars():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    search = ""

    if request.method == 'POST':

        search = request.form['search']

        cursor.execute(
            """
            SELECT id, title, department, year
            FROM circulars
            WHERE title LIKE ?
            """,
            ('%' + search + '%',)
        )

    else:

        cursor.execute(
            """
            SELECT id, title, department, year
            FROM circulars
            """
        )

    circulars = cursor.fetchall()

    conn.close()

    return render_template(
        'manage_circulars.html',
        circulars=circulars
    )

@app.route('/edit-circular/<int:circular_id>', methods=['GET', 'POST'])
def edit_circular(circular_id):

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        cursor.execute(
            """
            UPDATE circulars
            SET title=?, content=?
            WHERE id=?
            """,
            (title, content, circular_id)
        )

        conn.commit()

        conn.close()

        return redirect('/manage-circulars')

    cursor.execute(
        """
        SELECT id, title, content
        FROM circulars
        WHERE id=?
        """,
        (circular_id,)
    )

    circular = cursor.fetchone()

    conn.close()

    return render_template(
        'edit_circular.html',
        circular=circular
    )

@app.route('/all-students')
def all_students():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM students
        """
    )

    students = cursor.fetchall()

    conn.close()

    return render_template(
        'all_students.html',
        students=students
    )

@app.route('/upload-event', methods=['GET', 'POST'])
def upload_event():

    if request.method == 'POST':

        title = request.form['title']
        description = request.form['description']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT,
                description TEXT
            )
            """
        )

        cursor.execute(
            """
            INSERT INTO events
            (title, description)
            VALUES (?, ?)
            """,
            (title, description)
        )

        conn.commit()

        conn.close()

        return "Event Uploaded Successfully"

    return render_template('upload_event.html')

@app.route('/events')
def events():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            description TEXT
        )
        """
    )

    cursor.execute(
        "SELECT title, description FROM events"
    )

    events = cursor.fetchall()

    conn.close()

    return render_template(
        'events.html',
        events=events
    )

@app.route('/pending-circulars')
def pending_circulars():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT *
        FROM pending_circulars
        """
    )

    circulars = cursor.fetchall()

    conn.close()

    return render_template(
        'pending_circulars.html',
        circulars=circulars
    )

@app.route('/approve-circular/<int:circular_id>')
def approve_circular(circular_id):

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
        title,
        content,
        department,
        year,
        expiry_date
        FROM pending_circulars
        WHERE id=?
        """,
        (circular_id,)
    )

    circular = cursor.fetchone()

    if circular:

        cursor.execute(
            """
            INSERT INTO circulars
            (
            title,
            content,
            department,
            year,
            expiry_date
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            circular
        )

        cursor.execute(
            """
            DELETE FROM pending_circulars
            WHERE id=?
            """,
            (circular_id,)
        )

    conn.commit()

    conn.close()

    return redirect('/pending-circulars')

@app.route('/reject-circular/<int:circular_id>')
def reject_circular(circular_id):

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM pending_circulars
        WHERE id=?
        """,
        (circular_id,)
    )

    conn.commit()

    conn.close()

    return redirect('/pending-circulars')

@app.route('/department-circular', methods=['GET', 'POST'])
def department_circular():

    if request.method == 'POST':

        title = request.form['title']
        content = request.form['content']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO department_circulars
            (title, content, department)
            VALUES (?, ?, ?)
            """,
            (
                title,
                content,
                current_staff_department
            )
        )

        conn.commit()

        conn.close()

        return "Department Circular Uploaded"

    return render_template(
        'department_circular.html'
    )

@app.route('/view-staff-circulars')
def view_staff_circulars():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    # Executive Circulars
    cursor.execute(
        """
        SELECT title, content
        FROM circulars
        WHERE audience='ALL'
        OR audience='STAFF'
        """
    )
    

    executive_circulars = cursor.fetchall()

    cursor.execute(
        """
        SELECT title, description
        FROM events
        """
    )

    events = cursor.fetchall()

    # Department Circulars
    cursor.execute(
        """
        SELECT title, content
        FROM department_circulars
        WHERE department=?
        """,
        (current_staff_department,)
    )

    department_circulars = cursor.fetchall()

    conn.close()

    return render_template(
        'view_staff_circulars.html',
            executive_circulars=executive_circulars,
            department_circulars=department_circulars,
            events=events
    )

@app.route('/bus-info')
def bus_info():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    # Get student's bus number
    cursor.execute(
        """
        SELECT bus_no
        FROM students
        WHERE regno=?
        """,
        (userid,)
    )

    row = cursor.fetchone()

    bus_no = row[0]

    # Get bus details
    cursor.execute(
        """
        SELECT
        route_name,
        alternative_bus,
        note
        FROM buses
        WHERE bus_no=?
        """,
        (bus_no,)
    )

    bus_data = cursor.fetchone()

    route_name = bus_data[0]
    alternative_bus = bus_data[1]
    note = bus_data[2]
    cursor.execute(
        """
        SELECT status
        FROM bus_status
        WHERE bus_no=?
        """,
        (bus_no,)
    )

    status_row = cursor.fetchone()

    bus_status = status_row[0]
    recommended_bus = ""

    if bus_status == "CANCELLED":

        recommended_bus = alternative_bus

    conn.close()

    return render_template(
        'bus_info.html',
        bus_no=bus_no,
        route_name=route_name,
        alternative_bus=alternative_bus,
        note=note,
        bus_status=bus_status,
        recommended_bus=recommended_bus
    )

@app.route('/upload-timetable', methods=['GET', 'POST'])
def upload_timetable():

    if request.method == 'POST':

        department = request.form['department']
        year = request.form['year']
        title = request.form['title']
        content = request.form['content']

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO timetables
            (
                department,
                year,
                title,
                content
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                department,
                year,
                title,
                content
            )
        )

        conn.commit()
        conn.close()

        return "Timetable Uploaded Successfully"

    return render_template(
        'upload_timetable.html'
    )

@app.route('/view-timetable')
def view_timetable():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT title, content
        FROM timetables
        WHERE department=?
        AND year=?
        """,
        (
            department,
            year
        )
    )

    timetables = cursor.fetchall()

    conn.close()

    return render_template(
        'view_timetable.html',
        timetables=timetables
    )

@app.route('/logout')
def logout():

    global userid

    userid = ""

    return redirect('/')

@app.route('/debug')
def debug():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM circulars")

    rows = cursor.fetchall()

    conn.close()

    return str(rows)

@app.route('/upload-pdf', methods=['GET', 'POST'])
def upload_pdf():

    if request.method == 'POST':

        file = request.files['pdf_file']

        if file:

            filepath = os.path.join(
                app.config['UPLOAD_FOLDER'],
                file.filename
            )

            file.save(filepath)

            text = ""

            pdf_file = open(filepath, 'rb')

            pdf_reader = PyPDF2.PdfReader(pdf_file)

            for page in pdf_reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

            pdf_file.close()

            conn = sqlite3.connect('campusmind.db')

            cursor = conn.cursor()

            cursor.execute(
                """
                INSERT INTO pdf_circulars
                (filename, content)
                VALUES (?, ?)
                """,
                (file.filename, text)
            )

            conn.commit()

            conn.close()

            return "PDF Uploaded And Processed Successfully"

    return render_template('upload_pdf.html')

@app.route('/view-pdfs')
def view_pdfs():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute(
        "SELECT filename, content FROM pdf_circulars"
    )

    rows = cursor.fetchall()

    conn.close()

    return str(rows)

@app.route('/check-kb')
def check_kb():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute("""
    SELECT name
    FROM sqlite_master
    WHERE type='table'
    """)

    tables = cursor.fetchall()

    conn.close()

    return str(tables)

@app.route('/view-kb')
def view_kb():

    conn = sqlite3.connect('campusmind.db')

    cursor = conn.cursor()

    cursor.execute("""
    SELECT filename, content
    FROM knowledge_base
    ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    output = ""

    for row in rows:

        output += (
            "FILE: "
            + row[0]
            + "\n\n"
            + row[1][:500]
            + "\n\n-----------------\n\n"
        )

    return "<pre>" + output + "</pre>"

@app.route('/upload-knowledge', methods=['GET', 'POST'])
def upload_knowledge():
    global current_role
    if request.method == 'POST':

        file = request.files['file']

        filename = file.filename

        filepath = os.path.join(
            'uploads',
            filename
        )

        file.save(filepath)

        text = ""

        if filename.lower().endswith(".pdf"):

            reader = PdfReader(filepath)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:

                    text += page_text + "\n"

        elif filename.lower().endswith(".xlsx"):

            df = pd.read_excel(filepath)

            text = df.to_string()

        elif (
            filename.lower().endswith(".jpg")
            or filename.lower().endswith(".jpeg")
            or filename.lower().endswith(".png")
        ):

            image = Image.open(filepath)

            text = pytesseract.image_to_string(image)

        elif filename.lower().endswith(".docx"):

            doc = Document(filepath)

            for para in doc.paragraphs:

                text += para.text + "\n"

        conn = sqlite3.connect('campusmind.db')

        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO knowledge_base
            (
                filename,
                filetype,
                uploaded_by,
                department,
                content
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                filename,
                filename.split(".")[-1].upper(),
                current_role,
                "",
                text
            )
        )

        conn.commit()
        conn.close()

        return "PDF Uploaded Successfully"

    return render_template(
        'upload_knowledge.html'
    )

@app.route('/test-ocr')
def test_ocr():

    image = Image.open(
        r"uploads\Screenshot 2026-06-18 121211.png"
    )

    text = pytesseract.image_to_string(image)

    return "<pre>" + text + "</pre>"

@app.route("/api/login", methods=["POST"])
def api_login():
    print("LOGIN REQUEST RECEIVED")
    data = request.get_json()

    userid = data.get("userid", "").strip().upper()
    password = data.get("password", "").strip()

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    # Executive Login
    cursor.execute("""
        SELECT role, name, designation, email, photo
        FROM executives
        WHERE userid=? AND password=?
    """, (userid, password))

    executive = cursor.fetchone()

    if executive:
        conn.close()
        return jsonify({
            "success": True,
            "role": executive[0],
            "userid": userid,
            "name": executive[1],
            "designation": executive[2],
            "email": executive[3],
            "photo": executive[4]
        })

    # Staff Login
    cursor.execute("""
        SELECT role, department
        FROM staff_users
        WHERE userid=? AND password=?
    """, (userid, password))

    staff = cursor.fetchone()

    if staff:
        conn.close()
        return jsonify({
            "success": True,
            "role": staff[0],
            "department": staff[1],
            "userid": userid
        })

    # Temporary Student Login
    if userid == "24CS001" and password == "1234":

        cursor.execute("""
            SELECT name, department, year, section, bus_no
            FROM students
            WHERE regno=?
        """, (userid,))

        student = cursor.fetchone()

        conn.close()

        return jsonify({
            "success": True,
            "role": "STUDENT",
            "name": student[0],
            "department": student[1],
            "year": student[2],
            "section": student[3],
            "bus_no": student[4],
            "userid": userid
        })

    conn.close()

    return jsonify({
        "success": False,
        "message": "Invalid User ID or Password"
    })

@app.route("/api/upload-circular", methods=["POST"])
def api_upload_circular():

    title = request.form.get("title")
    department = request.form.get("department")
    year = request.form.get("year")
    section = request.form.get("section")
    bus_no = request.form.get("bus_no")
    audience = request.form.get("audience")
    expiry_date = request.form.get("expiry_date")
    role = request.form.get("role")

    uploaded_files = request.files.getlist("files")

    content = ""

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    for file in uploaded_files:

        if file.filename == "":
            continue

        filepath = os.path.join(
            app.config["UPLOAD_FOLDER"],
            file.filename
        )

        file.save(filepath)

        text = ""

        if file.filename.lower().endswith(".pdf"):

            reader = PdfReader(filepath)

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        elif file.filename.lower().endswith(".docx"):

            doc = Document(filepath)

            for para in doc.paragraphs:
                text += para.text + "\n"

        elif file.filename.lower().endswith(".xlsx"):

            df = pd.read_excel(filepath)

            text = df.to_string()

        elif (
            file.filename.lower().endswith(".png")
            or file.filename.lower().endswith(".jpg")
            or file.filename.lower().endswith(".jpeg")
        ):

            image = Image.open(filepath)

            text = pytesseract.image_to_string(image)

        else:

            text = f"Uploaded File: {file.filename}"

        content += text + "\n\n"

        cursor.execute(
            """
            INSERT INTO knowledge_base
            (
                filename,
                filetype,
                uploaded_by,
                department,
                content
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                file.filename,
                file.filename.split(".")[-1].upper(),
                role,
                department,
                text
            )
        )

    if role == "CEO":

        cursor.execute(
            """
            INSERT INTO circulars
            (
                title,
                content,
                department,
                year,
                section,
                bus_no,
                audience,
                expiry_date
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                content,
                department,
                year,
                section,
                bus_no,
                audience,
                expiry_date
            )
        )

    else:

        cursor.execute(
            """
            INSERT INTO pending_circulars
            (
                title,
                content,
                department,
                year,
                expiry_date,
                created_by
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                title,
                content,
                department,
                year,
                expiry_date,
                role
            )
        )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Circular uploaded successfully"
    })

@app.route("/api/upload-department-circular", methods=["POST"])
def api_upload_department_circular():

    data = request.get_json()

    title = data.get("title")
    content = data.get("content")
    department = data.get("department")

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO department_circulars
        (
            title,
            content,
            department
        )
        VALUES (?, ?, ?)
    """,
    (
        title,
        content,
        department
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Department Circular Uploaded"
    })

@app.route("/api/student/profile/<regno>")
def student_profile(regno):

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM students
        WHERE regno=?
    """, (regno,))

    student = cursor.fetchone()

    conn.close()

    if student is None:
        return jsonify({
            "success": False,
            "message": "Student not found"
        })

    return jsonify({
        "success": True,
        "student": dict(student)
    })

@app.route("/api/department-circulars/<department>")
def api_department_circulars(department):

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM department_circulars
        WHERE department=?
        ORDER BY id DESC
    """, (department,))

    circulars = cursor.fetchall()

    conn.close()

    return jsonify({
        "success": True,
        "circulars": [dict(c) for c in circulars]
    })

@app.route("/api/circulars")
def api_circulars():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM circulars
        ORDER BY id DESC
    """)

    circulars = cursor.fetchall()

    conn.close()

    return jsonify({
        "success": True,
        "circulars": [dict(c) for c in circulars]
    })

@app.route("/api/manage-circulars", methods=["GET"])
def api_manage_circulars():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            title,
            department,
            year,
            audience,
            expiry_date
        FROM circulars
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    circulars = []

    for row in rows:

        circulars.append({
            "id": row["id"],
            "title": row["title"],
            "department": row["department"],
            "year": row["year"],
            "audience": row["audience"],
            "expiry_date": row["expiry_date"]
        })

    conn.close()

    return jsonify({
        "success": True,
        "circulars": circulars
    })

@app.route("/api/delete-circular/<int:circular_id>", methods=["DELETE"])
def delete_circular(circular_id):

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM circulars
        WHERE id=?
        """,
        (circular_id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Circular deleted successfully"
    })

@app.route("/api/circular/<int:circular_id>", methods=["GET"])
def get_circular(circular_id):

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM circulars
        WHERE id=?
    """, (circular_id,))

    row = cursor.fetchone()

    conn.close()

    if row is None:
        return jsonify({
            "success": False,
            "message": "Circular not found"
        })

    return jsonify({
        "success": True,
        "circular": dict(row)
    })

@app.route("/api/update-circular/<int:circular_id>", methods=["PUT"])
def update_circular(circular_id):

    data = request.get_json()

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE circulars
        SET
            title=?,
            content=?,
            audience=?,
            expiry_date=?
        WHERE id=?
    """,
    (
        data["title"],
        data["content"],
        data["audience"],
        data["expiry_date"],
        circular_id
    ))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Circular updated successfully."
    })

@app.route("/api/events", methods=["GET"])
def api_events():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM events
        ORDER BY event_date
    """)

    rows = cursor.fetchall()

    conn.close()

    events = []

    for row in rows:

        events.append(dict(row))

    return jsonify({
        "success": True,
        "events": events
    })

@app.route("/api/create-event", methods=["POST"])
def create_event():

    file = request.files["file"]

    title = request.form.get("title")
    description = request.form.get("description")
    event_date = request.form.get("event_date")
    venue = request.form.get("venue")
    remarks = request.form.get("remarks")
    uploaded_by = request.form.get("uploaded_by")

    filename = file.filename

    filepath = os.path.join(
        "uploads",
        filename
    )

    file.save(filepath)

    text = ""

    if filename.lower().endswith(".pdf"):

        reader = PdfReader(filepath)

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:

                text += page_text + "\n"

    elif filename.lower().endswith(".docx"):

        doc = Document(filepath)

        for para in doc.paragraphs:

            text += para.text + "\n"

    elif filename.lower().endswith(".xlsx"):

        df = pd.read_excel(filepath)

        text = df.to_string()

    elif (
        filename.lower().endswith(".png")
        or filename.lower().endswith(".jpg")
        or filename.lower().endswith(".jpeg")
    ):

        image = Image.open(filepath)

        text = pytesseract.image_to_string(image)

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO events
        (
            title,
            description,
            event_date,
            venue,
            remarks,
            filename,
            filetype,
            content,
            uploaded_by
        )
        VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            description,
            event_date,
            venue,
            remarks,
            filename,
            filename.split(".")[-1].upper(),
            text,
            uploaded_by
        )
    )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Event created successfully."
    })

@app.route("/api/upload-department-circular-for-approval", methods=["POST"])
def upload_department_circular_for_approval():

    title = request.form.get("title")
    department = request.form.get("department")

    file = request.files["files"]

    filename = file.filename

    filepath = os.path.join(
        "uploads",
        filename
    )

    file.save(filepath)

    text = ""

    if filename.lower().endswith(".pdf"):

        reader = PdfReader(filepath)

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:

                text += page_text + "\n"

    elif filename.lower().endswith(".docx"):

        doc = Document(filepath)

        for para in doc.paragraphs:

            text += para.text + "\n"

    elif filename.lower().endswith(".xlsx"):

        df = pd.read_excel(filepath)

        text = df.to_string()

    elif (
        filename.lower().endswith(".png")
        or filename.lower().endswith(".jpg")
        or filename.lower().endswith(".jpeg")
    ):

        image = Image.open(filepath)

        text = pytesseract.image_to_string(image)

    conn = sqlite3.connect("campusmind.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO pending_department_circulars
        (
            title,
            content,
            department,
            filename,
            filetype
        )
        VALUES
        (?, ?, ?, ?, ?)
        """,
        (
            title,
            text,
            department,
            filename,
            filename.split(".")[-1].upper()
        )
    )

    conn.commit()

    conn.close()

    return jsonify({
        "success": True,
        "message": "Sent to Principal for approval."
    })

@app.route("/api/pending-department-circulars", methods=["GET"])
def pending_department_circulars():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM pending_department_circulars
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    circulars = []

    for row in rows:

        circulars.append(dict(row))

    return jsonify({
        "success": True,
        "circulars": circulars
    })

@app.route("/api/approve-department-circular/<int:id>", methods=["POST"])
def approve_department_circular(id):

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            title,
            content,
            department
        FROM pending_department_circulars
        WHERE id=?
    """, (id,))

    row = cursor.fetchone()

    if row:

        cursor.execute("""
            INSERT INTO department_circulars
            (
                title,
                content,
                department
            )
            VALUES
            (?, ?, ?)
        """, row)

        cursor.execute("""
            DELETE FROM pending_department_circulars
            WHERE id=?
        """, (id,))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/reject-department-circular/<int:id>", methods=["DELETE"])
def reject_department_circular(id):

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute("""
        DELETE FROM pending_department_circulars
        WHERE id=?
    """, (id,))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/upload-exam-circular", methods=["POST"])
def upload_exam_circular():

    file = request.files["files"]

    title = request.form.get("title")
    uploaded_by = request.form.get("role")

    filename = file.filename

    filepath = os.path.join(
        "uploads",
        filename
    )

    file.save(filepath)

    text = ""

    if filename.lower().endswith(".pdf"):

        reader = PdfReader(filepath)

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:

                text += page_text + "\n"

    elif filename.lower().endswith(".docx"):

        doc = Document(filepath)

        for para in doc.paragraphs:

            text += para.text + "\n"

    elif filename.lower().endswith(".xlsx"):

        df = pd.read_excel(filepath)

        text = df.to_string()

    elif (
        filename.lower().endswith(".png")
        or filename.lower().endswith(".jpg")
        or filename.lower().endswith(".jpeg")
    ):

        image = Image.open(filepath)

        text = pytesseract.image_to_string(image)

    conn = sqlite3.connect("campusmind.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO exam_circulars
        (
            title,
            content,
            filename,
            filetype,
            uploaded_by
        )
        VALUES
        (?, ?, ?, ?, ?)
    """,
    (
        title,
        text,
        filename,
        filename.split(".")[-1].upper(),
        uploaded_by
    ))

    conn.commit()

    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/exam-circulars", methods=["GET"])
def exam_circulars():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM exam_circulars
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    circulars = []

    for row in rows:

        circulars.append(dict(row))

    return jsonify({
        "success": True,
        "circulars": circulars
    })

@app.route("/api/delete-exam-circular/<int:id>", methods=["DELETE"])
def delete_exam_circular(id):

    conn = sqlite3.connect("campusmind.db")
    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM exam_circulars
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/uploads/<path:filename>")
def uploaded_file(filename):

    return send_from_directory(
        "uploads",
        filename
    )

@app.route("/api/create-department-event", methods=["POST"])
def create_department_event():

    file = request.files["file"]

    title = request.form.get("title")
    description = request.form.get("description")
    event_date = request.form.get("event_date")
    department = request.form.get("department")
    venue = request.form.get("venue")
    remarks = request.form.get("remarks")
    uploaded_by = request.form.get("uploaded_by")

    filename = file.filename

    filepath = os.path.join("uploads", filename)

    file.save(filepath)

    text = ""

    if filename.lower().endswith(".pdf"):

        reader = PdfReader(filepath)

        for page in reader.pages:

            page_text = page.extract_text()

            if page_text:

                text += page_text + "\n"

    elif filename.lower().endswith(".docx"):

        doc = Document(filepath)

        for para in doc.paragraphs:

            text += para.text + "\n"

    elif filename.lower().endswith(".xlsx"):

        df = pd.read_excel(filepath)

        text = df.to_string()

    elif filename.lower().endswith((".png", ".jpg", ".jpeg")):

        image = Image.open(filepath)

        text = pytesseract.image_to_string(image)

    conn = sqlite3.connect("campusmind.db")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO department_events
        (
            title,
            description,
            event_date,
            department,
            venue,
            remarks,
            filename,
            filetype,
            content,
            uploaded_by
        )
        VALUES
        (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        title,
        description,
        event_date,
        department,
        venue,
        remarks,
        filename,
        filename.split(".")[-1].upper(),
        text,
        uploaded_by
    ))

    conn.commit()

    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/department-events", methods=["GET"])
def department_events():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM department_events
        ORDER BY event_date DESC
    """)

    rows = cursor.fetchall()

    conn.close()

    events = []

    for row in rows:

        events.append(dict(row))

    return jsonify({
        "success": True,
        "events": events
    })

@app.route("/api/delete-department-event/<int:id>", methods=["DELETE"])
def delete_department_event(id):

    conn = sqlite3.connect("campusmind.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM department_events
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()

    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/delete-event/<int:id>", methods=["DELETE"])
def delete_event(id):

    conn = sqlite3.connect("campusmind.db")

    cursor = conn.cursor()

    cursor.execute(
        """
        DELETE FROM events
        WHERE id=?
        """,
        (id,)
    )

    conn.commit()

    conn.close()

    return jsonify({
        "success": True
    })

@app.route("/api/calendar", methods=["GET"])
def api_calendar():

    conn = sqlite3.connect("campusmind.db")
    conn.row_factory = sqlite3.Row

    cursor = conn.cursor()

    calendar = []

    # College Events
    cursor.execute("""
        SELECT *
        FROM events
    """)

    for row in cursor.fetchall():

        calendar.append({

            "title":row["title"],
            "start":row["event_date"],
            "color":"#2563eb",
            "type":"College Event",
            "description":row["description"],
            "venue":row["venue"],
            "remarks":row["remarks"]

        })

    # Department Events
    cursor.execute("""
        SELECT *
        FROM department_events
    """)

    for row in cursor.fetchall():

        calendar.append({

            "title":row["title"],
            "start":row["event_date"],
            "color":"#16a34a",
            "type":"Department Event",
            "description":row["description"],
            "venue":row["venue"],
            "remarks":row["remarks"]

        })

    # CEO Circulars
    cursor.execute("""
        SELECT *
        FROM circulars
    """)

    for row in cursor.fetchall():

        calendar.append({

            "title":row["title"],
            "start":row["expiry_date"],
            "color":"#dc2626",
            "type":"Circular",
            "description":row["content"],
            "venue":"",
            "remarks":""

        })

    # Department Circulars
    cursor.execute("""
        SELECT *
        FROM department_circulars
    """)

    for row in cursor.fetchall():

        calendar.append({

            "title":row["title"],
            "start":date.today().isoformat(),
            "color":"#ea580c",
            "type":"Department Circular",
            "description":row["content"],
            "venue":"",
            "remarks":""

        })

    # Exam Circulars
    cursor.execute("""
        SELECT *
        FROM exam_circulars
    """)

    for row in cursor.fetchall():

        calendar.append({

            "title":row["title"],
            "start":date.today().isoformat(),
            "color":"#7c3aed",
            "type":"Exam Circular",
            "description":row["content"],
            "venue":"",
            "remarks":""

        })

    conn.close()

    return jsonify({

        "success":True,

        "calendar":calendar

    })

if __name__ == "__main__":

    test_gemini()

    app.run(
    host="0.0.0.0",
    port=5000,
    debug=False
)