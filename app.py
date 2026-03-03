from flask import Flask, request, jsonify, render_template
import sqlite3
import os
from datetime import datetime
import requests
import csv
import io
import firebase_admin  # type: ignore
from firebase_admin import credentials, messaging  # type: ignore

try:
    from twilio.rest import Client
    TWILIO_AVAILABLE = True
except Exception:
    TWILIO_AVAILABLE = False

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional at runtime; environment variables still work
    pass

DB_PATH = os.path.join(os.path.dirname(__file__), 'attendance.db')

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            parent_phone TEXT NOT NULL
        )
    ''')
    # ensure parent_device_token column exists (migrate older DBs)
    cur.execute("PRAGMA table_info(students)")
    cols = [r[1] for r in cur.fetchall()]
    if 'parent_device_token' not in cols:
        try:
            cur.execute('ALTER TABLE students ADD COLUMN parent_device_token TEXT')
        except Exception:
            pass
    if 'photo_url' not in cols:
        try:
            cur.execute('ALTER TABLE students ADD COLUMN photo_url TEXT')
        except Exception:
            pass
    cur.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY(student_id) REFERENCES students(id)
        )
    ''')
    conn.commit()
    conn.close()

def send_sms(to_number: str, body: str):
    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    from_number = os.getenv('TWILIO_FROM_NUMBER')

    # Try Twilio first if available and configured
    if account_sid and auth_token and from_number and TWILIO_AVAILABLE:
        try:
            client = Client(account_sid, auth_token)
            message = client.messages.create(body=body, from_=from_number, to=to_number)
            print('SMS sent via Twilio, SID:', message.sid)
            return True
        except Exception as e:
            print('Twilio send failed:', e)

    # Fallback: Textbelt (free, rate-limited) if API key provided
    textbelt_key = os.getenv('TEXTBELT_API_KEY')
    if textbelt_key:
        try:
            resp = requests.post('https://textbelt.com/text', data={
                'phone': to_number,
                'message': body,
                'key': textbelt_key
            })
            j = resp.json()
            if j.get('success'):
                print('SMS sent via Textbelt')
                return True
            else:
                print('Textbelt failed:', j)
        except Exception as e:
            print('Textbelt send failed:', e)

    # Last fallback: console/log
    print('SMS not sent (no provider configured or all providers failed). Message would be:')
    print(f'To: {to_number}\n{body}')
    return False


def init_firebase():
    service_account = os.getenv('FIREBASE_SERVICE_ACCOUNT')
    try:
        if service_account and os.path.exists(service_account):
            cred = credentials.Certificate(service_account)
            firebase_admin.initialize_app(cred)
        else:
            # try default app credentials
            firebase_admin.initialize_app()
        return True
    except Exception as e:
        print('Firebase init failed:', e)
        return None


def send_push(device_token: str, title: str, body: str):
    try:
        message = messaging.Message(
            notification=messaging.Notification(title=title, body=body),
            token=device_token,
        )
        resp = messaging.send(message)
        print('Push sent, id:', resp)
        return True
    except Exception as e:
        print('Push send failed:', e)
        return False

app = Flask(__name__)
init_db()
init_firebase()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/students', methods=['GET'])
def list_students():
    conn = get_db_connection()
    students = conn.execute('SELECT * FROM students').fetchall()
    conn.close()
    return jsonify([dict(s) for s in students])

@app.route('/register', methods=['POST'])
def register_student():
    data = request.get_json()
    full_name = data.get('full_name')
    parent_phone = data.get('parent_phone')
    parent_device_token = data.get('parent_device_token')
    photo_url = data.get('photo_url')
    if not full_name or not parent_phone:
        return jsonify({'error':'full_name and parent_phone required'}), 400

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO students (full_name, parent_phone, parent_device_token, photo_url) VALUES (?, ?, ?, ?)', (full_name, parent_phone, parent_device_token, photo_url))
    conn.commit()
    student_id = cur.lastrowid
    conn.close()
    return jsonify({'id': student_id, 'full_name': full_name, 'parent_phone': parent_phone, 'photo_url': photo_url}), 201

@app.route('/attendance', methods=['POST'])
def mark_attendance():
    data = request.get_json()
    student_id = data.get('student_id')
    status = data.get('status', 'present')
    if not student_id:
        return jsonify({'error':'student_id required'}), 400

    # only send SMS for present status
    if status != 'present':
        return jsonify({'status':'ignored'}), 200

    timestamp = datetime.utcnow().astimezone().isoformat()
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute('INSERT INTO attendance (student_id, timestamp) VALUES (?, ?)', (student_id, timestamp))
    conn.commit()

    student = conn.execute('SELECT full_name, parent_phone, parent_device_token FROM students WHERE id = ?', (student_id,)).fetchone()
    conn.close()

    if not student:
        return jsonify({'error':'student not found'}), 404

    full_name = student['full_name']
    parent_phone = student['parent_phone']
    parent_device_token = student['parent_device_token']

    # format date and time
    dt = datetime.fromisoformat(timestamp)
    date_str = dt.strftime('%Y-%m-%d')
    time_str = dt.strftime('%H:%M:%S %Z')

    body = f"Hello — your child {full_name} was marked present on {date_str} at {time_str}."

    sent_sms = send_sms(parent_phone, body)

    sent_push = False
    if parent_device_token:
        sent_push = send_push(parent_device_token, 'Attendance marked', body)

    return jsonify({'student_id': student_id, 'timestamp': timestamp, 'sms_sent': sent_sms, 'push_sent': sent_push}), 201

@app.route('/upload-csv', methods=['POST'])
def upload_csv():
    if 'file' not in request.files:
        return jsonify({'error': 'no file provided'}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'empty filename'}), 400
    
    try:
        stream = io.StringIO(file.stream.read().decode('utf-8'))
        csv_reader = csv.DictReader(stream)
        conn = get_db_connection()
        cur = conn.cursor()
        count = 0
        for row in csv_reader:
            full_name = row.get('full_name') or row.get('name')
            parent_phone = row.get('parent_phone') or row.get('phone')
            photo_url = row.get('photo_url') or row.get('photo')
            parent_device_token = row.get('parent_device_token')
            
            if full_name and parent_phone:
                cur.execute('INSERT INTO students (full_name, parent_phone, photo_url, parent_device_token) VALUES (?, ?, ?, ?)',
                           (full_name, parent_phone, photo_url, parent_device_token))
                count += 1
        conn.commit()
        conn.close()
        return jsonify({'count': count, 'message': f'{count} students uploaded'}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/batch-attendance', methods=['POST'])
def batch_attendance():
    data = request.get_json()
    student_ids = data.get('student_ids', [])  # list of student IDs to mark present
    
    if not student_ids:
        return jsonify({'error': 'student_ids required'}), 400
    
    timestamp = datetime.utcnow().astimezone().isoformat()
    conn = get_db_connection()
    cur = conn.cursor()
    
    results = []
    for student_id in student_ids:
        try:
            cur.execute('INSERT INTO attendance (student_id, timestamp) VALUES (?, ?)', (student_id, timestamp))
            student = conn.execute('SELECT full_name, parent_phone, parent_device_token FROM students WHERE id = ?', (student_id,)).fetchone()
            if student:
                full_name = student['full_name']
                parent_phone = student['parent_phone']
                parent_device_token = student['parent_device_token']
                
                dt = datetime.fromisoformat(timestamp)
                date_str = dt.strftime('%Y-%m-%d')
                time_str = dt.strftime('%H:%M:%S %Z')
                body = f"Hello — your child {full_name} was marked present on {date_str} at {time_str}."
                
                sent_sms = send_sms(parent_phone, body)
                sent_push = False
                if parent_device_token:
                    sent_push = send_push(parent_device_token, 'Attendance marked', body)
                
                results.append({'student_id': student_id, 'sms_sent': sent_sms, 'push_sent': sent_push})
        except Exception as e:
            results.append({'student_id': student_id, 'error': str(e)})
    
    conn.commit()
    conn.close()
    return jsonify({'timestamp': timestamp, 'results': results}), 201

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
