# 🔐 Google OAuth Setup Guide

## ✅ What's Been Implemented

### Backend Changes
1. ✅ **User Model** - Added with Google OAuth support
2. ✅ **Authentication Service** - JWT + Google token verification
3. ✅ **Auth Router** - `/api/auth/google/login` endpoint
4. ✅ **Protected Endpoints** - All story APIs now require authentication
5. ✅ **Tunisian Arabic** - All responses in Tunisian dialect
6. ✅ **No More "Mabrouka"** - Uses `current_user.id` everywhere

---

## 🚀 Quick Start (5 Steps)

### Step 1: Install Dependencies (2 minutes)

```bash
cd backend
pip install -r requirements.txt
```

New packages installed:
- `python-jose[cryptography]` - JWT tokens
- `passlib[bcrypt]` - Password hashing (future use)
- `google-auth` - Google OAuth verification
- `google-auth-oauthlib` - OAuth flow
- `google-auth-httplib2` - HTTP transport

---

### Step 2: Set Up Google Cloud Project (10 minutes)

#### 2.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Name: "WiEmpower" or "Smart Irrigation"
4. Click "Create"

#### 2.2 Enable Google+ API

1. In your project, go to "APIs & Services" → "Library"
2. Search for "Google+ API"
3. Click "Enable"

#### 2.3 Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: **External**
   - App name: **WiEmpower**
   - User support email: Your email
   - Developer contact: Your email
   - Scopes: Add `email`, `profile`, `openid`
   - Test users: Add your Gmail address
   - Click "Save and Continue"

4. Create OAuth Client ID:
   - Application type: **Web application**
   - Name: **WiEmpower Web Client**
   - Authorized JavaScript origins:
     - `http://localhost:5173` (Vite dev server)
     - `http://localhost:3000` (React dev server)
     - `http://localhost:8000` (FastAPI)
   - Authorized redirect URIs:
     - `http://localhost:8000/api/auth/google/callback`
     - `http://localhost:5173` (for frontend)
   - Click "Create"

5. **IMPORTANT**: Copy your credentials:
   - Client ID: `123456789-abcdefg.apps.googleusercontent.com`
   - Client Secret: `GOCSPX-abc123...`

---

### Step 3: Configure Backend (2 minutes)

Create `.env` file in `backend/` folder:

```bash
# Copy from example
cp .env.example .env
```

Edit `.env` and add your Google credentials:

```bash
# Security & Authentication
SECRET_KEY=your-secret-key-here-use-openssl-rand-hex-32
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=10080

# Google OAuth
GOOGLE_CLIENT_ID=YOUR_CLIENT_ID_HERE.apps.googleusercontent.com
GOOGLE_CLIENT_SECRET=YOUR_CLIENT_SECRET_HERE
GOOGLE_REDIRECT_URI=http://localhost:8000/api/auth/google/callback
```

**Generate SECRET_KEY:**
```bash
# On Linux/Mac:
openssl rand -hex 32

# On Windows (PowerShell):
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
```

---

### Step 4: Initialize Database (1 minute)

The User model has been added. Recreate the database:

```bash
cd backend

# Delete old database
rm wiempower.db

# Start server (will create new database with User table)
python run.py
```

---

### Step 5: Test Authentication (5 minutes)

#### Backend Test:

```bash
# Server should be running
# Open: http://localhost:8000/docs

# You'll see new endpoints:
# POST /api/auth/google/login
# GET /api/auth/me
# PUT /api/auth/me
# POST /api/auth/logout
# DELETE /api/auth/me
```

---

## 📱 Frontend Integration

### Install Google OAuth Library

```bash
npm install @react-oauth/google
# or
yarn add @react-oauth/google
```

### Setup Google OAuth Provider

```jsx
// App.jsx or main.jsx
import { GoogleOAuthProvider } from '@react-oauth/google';

const GOOGLE_CLIENT_ID = "YOUR_CLIENT_ID_HERE.apps.googleusercontent.com";

function App() {
  return (
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
      <YourApp />
    </GoogleOAuthProvider>
  );
}
```

### Create Login Component

```jsx
// components/GoogleLogin.jsx
import { useGoogleLogin } from '@react-oauth/google';
import axios from 'axios';

function GoogleLoginButton() {
  const login = useGoogleLogin({
    onSuccess: async (tokenResponse) => {
      try {
        // Send token to backend
        const response = await axios.post(
          'http://localhost:8000/api/auth/google/login',
          { google_token: tokenResponse.access_token }
        );
        
        // Save JWT token
        localStorage.setItem('token', response.data.access_token);
        localStorage.setItem('user', JSON.stringify(response.data.user));
        
        // Show Tunisian welcome message
        alert(response.data.message_tn);
        
        // Redirect to dashboard
        window.location.href = '/dashboard';
      } catch (error) {
        console.error('Login failed:', error);
        alert('فشل الدخول. حاول مرة أخرى.');
      }
    },
    onError: () => {
      alert('فشل الدخول بحساب Google');
    }
  });

  return (
    <button
      onClick={() => login()}
      className="google-login-btn"
    >
      <img src="/google-icon.svg" alt="Google" />
      <span>دخول بحساب Google</span>
    </button>
  );
}

export default GoogleLoginButton;
```

### Create API Client with Auth

```javascript
// api/client.js
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
});

// Add token to all requests
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  response => response,
  error => {
    if (error.response?.status === 401) {
      // Token expired or invalid
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

### Use Protected API

```javascript
// Example: Get soil status
import api from './api/client';

async function getSoilStatus() {
  try {
    const response = await api.get('/story/soil-status');
    console.log(response.data.story.main_text); // Tunisian Arabic text
  } catch (error) {
    if (error.response?.status === 401) {
      // Not authenticated
      alert('لازم تدخل للحساب');
    }
  }
}
```

---

## 🧪 Testing the Flow

### 1. Test Google Login

```bash
# Start backend
cd backend
python run.py

# In frontend, click "Login with Google"
# Select your Google account
# Backend receives token
# Backend creates/updates user
# Backend returns JWT token
# Frontend saves token
# User is logged in!
```

### 2. Test Protected Endpoint

```bash
# With token in header
curl -X GET "http://localhost:8000/api/story/soil-status" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN_HERE"

# Response in Tunisian Arabic:
{
  "story": {
    "title": "حالة التربة",
    "main_text": "التربة ناشفة شوية...",
    "tone": "concerned"
  },
  ...
}
```

### 3. Test Without Token

```bash
# Without token
curl -X GET "http://localhost:8000/api/story/soil-status"

# Response:
{
  "detail": "لازم تدخل للحساب باش تستعمل هذا"
}
```

---

## 🎯 What Changed

### Before (Insecure)
```python
@router.get("/soil-status")
async def get_soil_status_story(
    user_id: str = "mabrouka",  # ❌ Hardcoded
    db: Session = Depends(get_db)
):
    # Anyone can access
    # Always returns "mabrouka" data
```

### After (Secure)
```python
@router.get("/soil-status")
async def get_soil_status_story(
    current_user: User = Depends(get_current_user),  # ✅ Authenticated
    db: Session = Depends(get_db)
):
    # Requires valid JWT token
    # Returns current user's data
    # Each user sees only their data
```

---

## 🌍 All Responses in Tunisian Arabic

### Authentication Messages
```python
# Login success (new user)
"مرحبا بيك يا أحمد! حسابك تصنع بنجاح 🎉"

# Login success (returning user)
"أهلا وسهلا يا أحمد! 👋"

# Unauthorized
"لازم تدخل للحساب باش تستعمل هذا"

# Account suspended
"الحساب متاعك موقوف"

# Profile updated
"المعلومات تبدلت بنجاح ✅"

# Logout
"خرجت من الحساب بنجاح. بسلامة! 👋"

# Account deleted
"الحساب متاعك تحذف. نتمناو نشوفوك مرة أخرى 😢"
```

### Story API Messages
All story endpoints return Tunisian Arabic text:
- Soil status: "التربة ناشفة برشة!"
- Irrigation: "لازم نسقي دلوقتي"
- Weather: "الجو اليوم سخون برشة"
- Pump: "الموتور يخدم دلوقتي"
- Savings: "وفّرنا 120 لتر ماء!"

---

## 🔒 Security Features

### ✅ Implemented
1. **JWT Authentication** - Secure token-based auth
2. **Google OAuth** - No password management needed
3. **User Isolation** - Each user sees only their data
4. **Token Expiration** - 7 days (configurable)
5. **HTTPS Ready** - Works with SSL in production
6. **CORS Configured** - Only allowed origins

### 🚧 Recommended (Future)
1. **Refresh Tokens** - Long-lived sessions
2. **Rate Limiting** - Prevent abuse
3. **IP Whitelisting** - Extra security
4. **2FA** - Two-factor authentication
5. **Audit Logging** - Track all actions

---

## 📊 Database Changes

### New Table: `users`
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    email VARCHAR UNIQUE NOT NULL,
    full_name VARCHAR NOT NULL,
    picture VARCHAR,
    google_id VARCHAR UNIQUE,
    language VARCHAR DEFAULT 'tn',
    timezone VARCHAR DEFAULT 'Africa/Tunis',
    is_active BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT TRUE,
    created_at DATETIME,
    last_login DATETIME
);
```

### Updated Tables
All user-related tables now use `user_id INTEGER` instead of `user_id VARCHAR`:
- `user_preferences`
- `notifications`
- `crops`
- `irrigation_schedules`
- `water_usage_logs`
- `insights`
- `irrigation_events`

---

## 🐛 Troubleshooting

### Error: "Could not verify your Google account"
**Solution:** Check that:
1. GOOGLE_CLIENT_ID is correct in `.env`
2. Token is valid (not expired)
3. Google+ API is enabled

### Error: "لازم تدخل للحساب"
**Solution:** 
1. Check token is in Authorization header
2. Token format: `Bearer YOUR_TOKEN_HERE`
3. Token not expired

### Error: "Database locked"
**Solution:**
1. Close all database connections
2. Delete `wiempower.db`
3. Restart server

### Error: "User already exists"
**Solution:**
- User registered with same email
- This is normal, just login

---

## ✅ Checklist

- [ ] Google Cloud Project created
- [ ] OAuth credentials obtained
- [ ] `.env` file configured
- [ ] Dependencies installed
- [ ] Database recreated
- [ ] Backend starts successfully
- [ ] Can access `/docs`
- [ ] Frontend Google OAuth configured
- [ ] Can login with Google
- [ ] Receives JWT token
- [ ] Can access protected endpoints
- [ ] All responses in Tunisian Arabic

---

## 🎉 Success!

You now have:
- ✅ **Secure authentication** with Google OAuth
- ✅ **Protected APIs** - No more public access
- ✅ **Multi-user support** - No more "mabrouka"
- ✅ **Tunisian Arabic** - All responses localized
- ✅ **Production-ready** - JWT tokens, user isolation

**Next steps:**
1. Build frontend login page
2. Integrate Google OAuth button
3. Test full authentication flow
4. Deploy to production!

**Good luck! 🚀🌱💧**
