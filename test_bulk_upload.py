from app import app
import io

# Test CSV bulk upload
csv_content = """full_name,parent_phone,photo_url
Raj Kumar,+919876543210,https://example.com/raj.jpg
Priya Singh,+919123456789,https://example.com/priya.jpg
Amit Patel,+918765432109,https://example.com/amit.jpg"""

with app.test_client() as c:
    # Upload CSV
    r = c.post('/upload-csv', data={'file': (io.BytesIO(csv_content.encode()), 'test.csv')})
    print('CSV UPLOAD', r.status_code, r.get_data(as_text=True))
    
    # Get all students
    r2 = c.get('/students')
    students = r2.get_json()
    print('STUDENTS:', len(students), 'students found')
    
    # Mark batch attendance
    student_ids = [s['id'] for s in students[-3:]]  # last 3 uploaded
    r3 = c.post('/batch-attendance', json={'student_ids': student_ids})
    print('BATCH ATTEND', r3.status_code)
    print(r3.get_data(as_text=True)[:200])  # print first 200 chars
