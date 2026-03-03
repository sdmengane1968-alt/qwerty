import requests
import time
import sys

for i in range(20):
    try:
        r = requests.post('http://127.0.0.1:5000/register', json={'full_name':'Test Student','parent_phone':'+10000000000'})
        print('REGISTER', r.status_code, r.text)
        break
    except Exception as e:
        time.sleep(0.5)
else:
    print('Failed to connect to server', file=sys.stderr)
    sys.exit(1)

r2 = requests.post('http://127.0.0.1:5000/attendance', json={'student_id': r.json().get('id'), 'status':'present'})
print('ATTEND', r2.status_code, r2.text)
