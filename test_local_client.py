from app import app

with app.test_client() as c:
    r = c.post('/register', json={'full_name':'Test Student','parent_phone':'+10000000000'})
    print('REGISTER', r.status_code, r.get_data(as_text=True))
    data = r.get_json()
    r2 = c.post('/attendance', json={'student_id': data['id'], 'status':'present'})
    print('ATTEND', r2.status_code, r2.get_data(as_text=True))
