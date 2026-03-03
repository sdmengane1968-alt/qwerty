# Deploy Attendance System to Replit (Free)

This guide walks you through deploying the Flask attendance app to Replit in ~5 minutes.

## What you'll get
- Free public URL (e.g., `https://attendance-app.replit.dev`)
- Working attendance registration and marking
- SMS notifications (via Textbelt fallback) or push notifications (if Firebase is set up)

## Prerequisites
- A Replit account (free at https://replit.com)
- Optional: Twilio trial account for SMS (https://twilio.com)
- Optional: Firebase project for push notifications (https://console.firebase.google.com)

## Steps

### 1. Upload to Replit
1. Go to https://replit.com
2. Click **+ Create Replit**
3. Choose **Import from GitHub** (if you have a GitHub repo) or **Upload**
4. If uploading, select all files from the `backend` folder
5. Replit will detect this is a Python project; click **Create**

### 2. Install dependencies (automatic)
- Replit should auto-detect `requirements.txt` and install packages
- Wait ~2 minutes for the install to finish

### 3. Add environment variables (optional but recommended)

Click **Secrets** (lock icon) in the left sidebar and add:

```
TEXTBELT_API_KEY=textbelt
```

This enables SMS fallback (free tier, rate-limited).

For Twilio SMS (more reliable):
```
TWILIO_ACCOUNT_SID=your_sid_here
TWILIO_AUTH_TOKEN=your_token_here
TWILIO_FROM_NUMBER=+1234567890
```

For Firebase push notifications (free, unlimited):
1. Create a Firebase project at https://console.firebase.google.com
2. Generate a service account key (Service Accounts tab)
3. Copy the entire JSON key and paste into a Replit Secret:
```
FIREBASE_SERVICE_ACCOUNT={"type":"service_account","project_id":"..."}
```

### 4. Run the app
1. Click **Run** at the top
2. Wait ~30 seconds for Flask to start
3. A public URL will appear (e.g., `https://attendance-app.replit.dev`)

### 5. Test it
1. Open the public URL in your browser
2. **Register a student:**
   - Full name: `Swapnil`
   - Parent phone: `+917767901787`
   - (Optional) Parent Device Token: (leave blank for SMS-only, or paste an FCM token)
3. **Mark Present** next to the student
4. Check the browser console or Replit logs for SMS/push delivery status

---

## What happens when you mark a student present?

1. **Attendance is recorded** in the SQLite database with exact timestamp
2. **SMS is sent** (tries Twilio → Textbelt → logs to console)
3. **Push notification sent** (if device token is registered)
4. **Response includes:** `student_id`, `timestamp`, `sms_sent`, `push_sent`

## Troubleshooting

| Issue | Fix |
|-------|-----|
| App won't start | Check Replit logs; ensure Python 3.8+ and `requirements.txt` exists |
| SMS not sent | Textbelt is blocked for some countries; use Twilio trial or ignore |
| Push not sent | Firebase credentials not set; check Replit Secrets |
| Database error | Delete `attendance.db` and restart the app |

## Next steps

- **For production:** use a paid SMS provider (Twilio, Plivo, AWS SNS) and a real database (PostgreSQL)
- **For more features:** add delete/edit attendance, download reports, teacher login
- **For mobile:** wrap in React Native + FCM for a native mobile app

---

**Questions?** Check `README.md` for more details.
