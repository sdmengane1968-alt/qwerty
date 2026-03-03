import base64
import os
from app import app

# Read local photo and convert to base64 data URI
photo_path = r"C:\Users\HP\Downloads\Swapnil.jpg"

if not os.path.exists(photo_path):
    print(f"ERROR: Photo not found at {photo_path}")
    exit(1)

with open(photo_path, 'rb') as f:
    photo_data = base64.b64encode(f.read()).decode('utf-8')
    photo_uri = f"data:image/jpeg;base64,{photo_data}"

print(f"✅ Photo loaded ({len(photo_data)} chars)")

# Test with Flask test client
with app.test_client() as c:
    # Register Swapnil with photo
    r = c.post('/register', json={
        'full_name': 'Swapnil',
        'parent_phone': '+917767901787',
        'photo_url': photo_uri  # data URI, will display in browser
    })
    print('REGISTER', r.status_code, r.get_data(as_text=True)[:100])
    
    data = r.get_json()
    student_id = data['id']
    
    # Mark attendance (send SMS)
    r2 = c.post('/attendance', json={'student_id': student_id, 'status': 'present'})
    print('\nATTENDANCE', r2.status_code)
    resp = r2.get_json()
    
    print('\n' + '='*60)
    print('SMS MESSAGE THAT WOULD BE SENT:')
    print('='*60)
    print(f"To: {data['parent_phone']}")
    print(f"Body: Hello — your child Swapnil was marked present on 2026-02-08 at {resp['timestamp'].split('T')[1][:8]}")
    print('='*60)
    
    if resp['sms_sent']:
        print("✅ SMS SENT!")
    else:
        print("❌ SMS NOT SENT (Textbelt blocked for India)")
        print("   To enable real SMS: add Twilio creds to .env")
