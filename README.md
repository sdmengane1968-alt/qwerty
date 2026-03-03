# Student Attendance Management (with parental SMS notifications)

This is a minimal web app (Flask + SQLite) that lets teachers register students and mark attendance. When a student is marked "present" the system sends an SMS to the registered parent number containing the student's full name and the exact date/time.

## Features

- **Bulk CSV upload** — upload 100+ students at once with photos
- **Photo grid view** — see all students with their photos in one screen
- **Batch attendance marking** — select multiple students and mark them all present at once
- **One-click SMS/push** — send notifications to all selected parents instantly
- **Multi-channel notifications:**
  - FCM push (free, unlimited)
  - Twilio SMS (reliable, paid)
  - Textbelt SMS (free, rate-limited)
  - Console fallback (for testing)

Setup
1. Create and activate a Python virtualenv.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Create a `.env` file (or set environment variables) with your Twilio credentials, or leave blank to use the console fallback.

```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+15551234567
```

3. Run the app:

```powershell
python app.py
```

4. Open `http://localhost:5000`.

CSV Bulk Upload

To register many students at once:
1. Create a CSV file with columns: `full_name, parent_phone, photo_url (optional), parent_device_token (optional)`
   ```
   full_name,parent_phone,photo_url
   Swapnil,+917767901787,https://example.com/swapnil.jpg
   Raj Kumar,+919876543210,https://example.com/raj.jpg
   ```
2. Open the app and go to "Upload CSV"
3. Select your CSV file and click "Upload CSV"
4. Students appear in the photo grid
5. Check boxes to select students, then click "Send SMS/Push to Selected"

Notes
- SMS sending uses the Twilio Python SDK. If Twilio variables are not set or the library is missing, messages will be printed to console instead of sent.
- Parent phone numbers should be in E.164 format (e.g. `+15551234567`).
- Photo URLs must be publicly accessible (http/https). If a photo fails to load, a placeholder is shown.

Textbelt fallback (free, rate-limited)

If you prefer a free option for small tests, set `TEXTBELT_API_KEY` in your `.env` (demo key `textbelt` exists but is rate-limited). The app will try Twilio first (if configured) and automatically fall back to Textbelt when Twilio is not available. If neither provider is configured, messages are printed to the console.


Replit quick deploy

**Step 1:** Create a new Replit project
- Go to https://replit.com and sign up or log in.
- Click "+ Create Replit" and choose "Import from GitHub" or "Upload files".
- If importing from GitHub, paste the repo URL or upload all files from this folder.

**Step 2:** Add environment secrets (for SMS, Firebase, etc.)
- Click **Secrets** (lock icon) in the left sidebar.
- Add the following keys (leave blank if not using a provider):
  - `TWILIO_ACCOUNT_SID` — your Twilio SID (optional, SMS via Twilio)
  - `TWILIO_AUTH_TOKEN` — your Twilio auth token (optional, SMS via Twilio)
  - `TWILIO_FROM_NUMBER` — your Twilio phone number like `+1234567890` (optional)
  - `TEXTBELT_API_KEY` — set to `textbelt` for demo Textbelt (optional, but free-tier SMS)
  - `FIREBASE_SERVICE_ACCOUNT` — path is not needed on Replit; instead, set this to your Firebase service account JSON (copy the entire JSON as a secret), or skip if using push notifications

**Step 3:** Run the app
- Click **Run** at the top. The `.replit` file will execute `python app.py`.
- After ~30 seconds, a public URL will appear (e.g., `https://your-replit-name.replit.dev`).

**Step 4:** Test the app
- Open the public URL in your browser.
- Register a student with `full_name` and `parent_phone` (in E.164 format, e.g. `+917767901787`).
- Click **Mark Present** to trigger an attendance record and send SMS/push.
- Check the browser console and Replit logs for SMS fallback/push info.

**Step 5 (optional):** Set up Firebase for push notifications
- (See Firebase setup section below.)
- If configured, parents will receive instant browser/mobile push notifications when marked present.

Local `.env` file

Create a `.env` file (same folder as `app.py`) with your Twilio values or leave blank for console-only SMS fallback.

```
TWILIO_ACCOUNT_SID=your_account_sid
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_FROM_NUMBER=+15551234567
TEXTBELT_API_KEY=textbelt
FIREBASE_SERVICE_ACCOUNT=path/to/serviceAccountKey.json
```

Firebase setup (for free push notifications)

1. Create a Firebase project at https://console.firebase.google.com and enable Cloud Messaging.
2. Create a Web app in the Firebase console and copy the Web SDK config; paste it into `templates/index.html` where indicated.
3. Generate a service account key (JSON) from Project Settings → Service Accounts and save it locally. Set `FIREBASE_SERVICE_ACCOUNT` in `.env` to its path.
4. The server will use `firebase-admin` to send push notifications to device tokens parents register.

Frontend device registration

- When you open the app in a browser, it will attempt to acquire an FCM token and display it at the top of the page. Copy that token to the "Parent Device Token" field when registering a student so the server can send push notifications.

