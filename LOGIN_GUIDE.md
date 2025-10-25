# 🔐 Login Credentials & Testing Guide

## Available Test Users

### Admin Account ⭐ (RECOMMENDED)
- **Email**: `veerajmatnale@gmail.com`
- **Password**: `admin123`
- **Role**: ADMIN
- **Status**: Active ✅

### Operator Account  
- **Email**: `user@example.com`
- **Password**: `password123` (or whatever was set during creation)
- **Role**: OPERATOR
- **Status**: Active ✅

---

## How to Login

1. Go to: `http://localhost:3000/login`
2. Enter one of the emails above in the "Username" field
3. Enter the corresponding password
4. Click "Log In"
5. You should be redirected to the dashboard

---

## If Login Fails

### Check 1: Verify Backend is Running
```powershell
# Check if port 8000 is open
netstat -ano | findstr :8000
```

If not running, start it:
```powershell
cd c:\Users\VEERAJ\Desktop\VOK-LeadGen
.\venv\Scripts\Activate.ps1
$env:HUNTER_API_KEY="YOUR_HUNTER_API_KEY"
python -m uvicorn app.main:app --port 8000 --host 127.0.0.1
```

### Check 2: Verify Frontend Can Reach Backend
Open browser console (F12) and check:
- Network tab: Are login requests succeeding or failing?
- Console tab: Any JavaScript errors?

### Check 3: Test API Directly
```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=veerajmatnale@gmail.com&password=password123"
```

### Check 4: Verify Database User
```powershell
cd c:\Users\VEERAJ\Desktop\VOK-LeadGen
.\venv\Scripts\Activate.ps1
python check_users.py
```

---

## Dashboard After Login

Once logged in successfully, you'll see:
- ✅ Professional sidebar navigation
- ✅ Top navbar with user profile
- ✅ 4 stat cards with real metrics
- ✅ 3 beautiful charts (Performance, Sources, Status)
- ✅ Quick actions panel
- ✅ Pro tips section

---

## Common Issues & Solutions

### "Incorrect email or password"
- Double-check the email is exactly: `veerajmatnale@gmail.com`
- Verify the password is correct
- Check that database user is marked as `Active`

### "Cannot reach API"
- Ensure backend is running on port 8000
- Check backend logs for errors
- Verify CORS is properly configured

### "Page keeps redirecting to login"
- Check browser DevTools → Application → LocalStorage
- Verify `access_token` is being saved
- Check for 401 errors in Network tab

---

## To Reset Password or Create New User

If you forget the password:
```powershell
cd c:\Users\VEERAJ\Desktop\VOK-LeadGen
.\venv\Scripts\Activate.ps1
python reset_admin_password.py
```

To create a new user via API:
```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newuser@example.com",
    "name": "New User",
    "password": "securepassword123",
    "role": "OPERATOR"
  }'
```

---

## Working Backend Endpoints

- ✅ `/api/auth/login` - Login with email/password
- ✅ `/api/auth/register` - Register new user
- ✅ `/api/auth/me` - Get current user info
- ✅ `/api/leads` - Get all leads
- ✅ `/api/enrichment/stats` - Get enrichment statistics
- ✅ `/api/scraping/jobs` - Get scraping jobs

All endpoints require valid `Authorization: Bearer <token>` header except register.

---
