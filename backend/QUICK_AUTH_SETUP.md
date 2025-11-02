# ⚡ Quick Authentication Setup Guide

**Time Required:** 4-6 hours  
**Difficulty:** Medium  
**Priority:** CRITICAL for production

---

## 📦 Step 1: Install Dependencies (5 minutes)

```bash
cd backend
pip install python-jose[cryptography] passlib[bcrypt] python-multipart
pip freeze > requirements.txt
```

---

## 🗄️ Step 2: Add User Model (10 minutes)

Add to `models.py`:

```python
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    phone = Column(String, nullable=True)
    
    # Profile
    language = Column(String, default="tn")  # tn, ar, fr, en
    timezone = Column(String, default="Africa/Tunis")
    
    # Status
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    is_admin = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relationships
    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    crops = relationship("Crop", back_populates="user")
    notifications = relationship("Notification", back_populates="user")
```

Update existing models to add relationships:

```python
# UserPreference
class UserPreference(Base):
    # ... existing fields
    user = relationship("User", back_populates="preferences")

# Crop
class Crop(Base):
    # ... existing fields
    user_id = Column(Integer, ForeignKey("users.id"), index=True)  # CHANGE FROM STRING
    user = relationship("User", back_populates="crops")

# Notification
class Notification(Base):
    # ... existing fields
    user_id = Column(Integer, ForeignKey("users.id"), index=True)  # CHANGE FROM STRING
    user = relationship("User", back_populates="notifications")
```

---

## 🔐 Step 3: Create Auth Service (30 minutes)

Create `services/auth_service.py`:

```python
from passlib.context import CryptContext
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
from config import settings

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# JWT settings
SECRET_KEY = settings.SECRET_KEY  # Add to config.py
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 days

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """Hash a password"""
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """Create JWT access token"""
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def decode_access_token(token: str) -> Optional[dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None
```

---

## 🔧 Step 4: Update Config (5 minutes)

Add to `config.py`:

```python
class Settings(BaseSettings):
    # ... existing settings
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    
    # Password requirements
    MIN_PASSWORD_LENGTH: int = 8
    REQUIRE_PASSWORD_UPPERCASE: bool = True
    REQUIRE_PASSWORD_NUMBER: bool = True
```

Add to `.env`:

```bash
SECRET_KEY=generate-a-random-secret-key-here-use-openssl-rand-hex-32
```

---

## 🛣️ Step 5: Create Auth Router (1 hour)

Create `routers/auth.py`:

```python
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from database import get_db
from models import User, UserPreference
from services.auth_service import (
    verify_password,
    get_password_hash,
    create_access_token,
    decode_access_token
)

router = APIRouter()

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


# Dependency to get current user
async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    user_id: int = payload.get("sub")
    if user_id is None:
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_exception
    
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    return user


# Optional: For endpoints that work with or without auth
async def get_current_user_optional(
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """Get current user if authenticated, None otherwise"""
    if not token:
        return None
    try:
        return await get_current_user(token, db)
    except:
        return None


@router.post("/register")
async def register(
    email: str,
    password: str,
    full_name: str,
    phone: Optional[str] = None,
    language: str = "tn",
    db: Session = Depends(get_db)
):
    """
    Register a new user
    
    Example:
    ```json
    {
        "email": "mabrouka@example.com",
        "password": "SecurePass123",
        "full_name": "Mabrouka Ben Ali",
        "phone": "+216 12 345 678",
        "language": "tn"
    }
    ```
    """
    # Validate email
    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="Invalid email address")
    
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Validate password
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    # Create user
    hashed_password = get_password_hash(password)
    new_user = User(
        email=email,
        hashed_password=hashed_password,
        full_name=full_name,
        phone=phone,
        language=language
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Create default preferences
    default_prefs = UserPreference(
        user_id=new_user.id,
        auto_irrigation_enabled=False,
        require_approval=True,
        notify_on_irrigation=True,
        notify_on_alert=True,
        field_name="My Farm",
        crop_type="tomatoes"
    )
    db.add(default_prefs)
    db.commit()
    
    # Generate token
    access_token = create_access_token(data={"sub": new_user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": new_user.id,
            "email": new_user.email,
            "full_name": new_user.full_name,
            "language": new_user.language
        }
    }


@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    """
    Login with email and password
    
    Returns JWT access token
    """
    # Find user by email
    user = db.query(User).filter(User.email == form_data.username).first()
    
    # Verify password
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # Check if user is active
    if not user.is_active:
        raise HTTPException(status_code=400, detail="Inactive user")
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    
    # Generate token
    access_token = create_access_token(data={"sub": user.id})
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "language": user.language
        }
    }


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information
    
    Requires authentication
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "phone": current_user.phone,
        "language": current_user.language,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at.isoformat(),
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None
    }


@router.put("/me")
async def update_current_user(
    full_name: Optional[str] = None,
    phone: Optional[str] = None,
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user information
    """
    if full_name:
        current_user.full_name = full_name
    if phone:
        current_user.phone = phone
    if language:
        current_user.language = language
    
    db.commit()
    db.refresh(current_user)
    
    return {"message": "Profile updated successfully"}


@router.post("/change-password")
async def change_password(
    old_password: str,
    new_password: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Change user password
    """
    # Verify old password
    if not verify_password(old_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
    
    # Validate new password
    if len(new_password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    
    # Update password
    current_user.hashed_password = get_password_hash(new_password)
    db.commit()
    
    return {"message": "Password changed successfully"}
```

---

## 🔗 Step 6: Register Auth Router (5 minutes)

Update `main.py`:

```python
from routers import sensors, irrigation, dashboard, weather, websocket, preferences, notifications, crops, insights, analytics, story, auth

# Add auth router
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
```

---

## 🛡️ Step 7: Protect Endpoints (2-3 hours)

Update ALL routers to require authentication. Example for `story.py`:

```python
from routers.auth import get_current_user
from models import User

@router.get("/soil-status")
async def get_soil_status_story(
    current_user: User = Depends(get_current_user),  # ADD THIS
    db: Session = Depends(get_db)
):
    """
    Button: 🌱 شنوة حال التربة؟ (How's the soil?)
    
    Returns story about current soil condition
    """
    # Use current_user.id instead of hardcoded "mabrouka"
    latest = db.query(SensorReading)\
        .filter(SensorReading.user_id == current_user.id)\  # CHANGE THIS
        .order_by(SensorReading.timestamp.desc())\
        .first()
    
    # ... rest of code
```

**Repeat for ALL endpoints in:**
- `routers/story.py` (8 endpoints)
- `routers/preferences.py` (6 endpoints)
- `routers/notifications.py` (5 endpoints)
- `routers/crops.py` (4 endpoints)
- `routers/insights.py` (3 endpoints)
- `routers/analytics.py` (4 endpoints)

---

## 🗃️ Step 8: Database Migration (30 minutes)

```bash
# Install Alembic
pip install alembic

# Initialize migrations
alembic init migrations

# Edit alembic.ini - set database URL
# sqlalchemy.url = sqlite:///./wiempower.db

# Edit migrations/env.py - import Base
from database import Base
target_metadata = Base.metadata

# Create initial migration
alembic revision --autogenerate -m "Add authentication"

# Apply migration
alembic upgrade head
```

---

## 🧪 Step 9: Test Authentication (30 minutes)

```bash
# Start server
python run.py

# Test registration
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "TestPass123",
    "full_name": "Test User",
    "language": "tn"
  }'

# Test login
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=test@example.com&password=TestPass123"

# Save the access_token from response

# Test protected endpoint
curl -X GET "http://localhost:8000/api/auth/me" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"

# Test story endpoint with auth
curl -X GET "http://localhost:8000/api/story/soil-status" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE"
```

---

## 📱 Step 10: Frontend Integration (1 hour)

```javascript
// auth.js
const API_URL = 'http://localhost:8000/api';

export async function register(email, password, fullName) {
  const response = await fetch(`${API_URL}/auth/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ email, password, full_name: fullName, language: 'tn' })
  });
  
  if (!response.ok) throw new Error('Registration failed');
  
  const data = await response.json();
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify(data.user));
  
  return data;
}

export async function login(email, password) {
  const formData = new URLSearchParams();
  formData.append('username', email);
  formData.append('password', password);
  
  const response = await fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body: formData
  });
  
  if (!response.ok) throw new Error('Login failed');
  
  const data = await response.json();
  localStorage.setItem('token', data.access_token);
  localStorage.setItem('user', JSON.stringify(data.user));
  
  return data;
}

export function logout() {
  localStorage.removeItem('token');
  localStorage.removeItem('user');
}

export function getToken() {
  return localStorage.getItem('token');
}

export function isAuthenticated() {
  return !!getToken();
}

// api.js - Axios interceptor
import axios from 'axios';
import { getToken } from './auth';

const api = axios.create({
  baseURL: 'http://localhost:8000/api'
});

// Add token to all requests
api.interceptors.request.use(config => {
  const token = getToken();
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
      // Redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

---

## ✅ Verification Checklist

- [ ] Dependencies installed
- [ ] User model added
- [ ] Auth service created
- [ ] Auth router created
- [ ] Auth router registered in main.py
- [ ] All endpoints protected
- [ ] Database migrated
- [ ] Registration works
- [ ] Login works
- [ ] Token validation works
- [ ] Protected endpoints require auth
- [ ] Frontend can login
- [ ] Frontend can access protected endpoints

---

## 🚨 Common Issues

### Issue 1: "SECRET_KEY not found"
**Solution:** Add to `.env`:
```bash
SECRET_KEY=$(openssl rand -hex 32)
```

### Issue 2: "Cannot import User"
**Solution:** Make sure User model is imported in `models.py` and exported

### Issue 3: "401 Unauthorized"
**Solution:** Check token is being sent in header:
```
Authorization: Bearer YOUR_TOKEN_HERE
```

### Issue 4: "Database locked"
**Solution:** Close all database connections, restart server

---

## 📚 Next Steps After Auth

1. **Add email verification** (optional)
2. **Add password reset** (optional)
3. **Add refresh tokens** (recommended)
4. **Add role-based access control** (if needed)
5. **Add rate limiting** (recommended)
6. **Add audit logging** (recommended)

---

## 🎯 Summary

After completing this guide, you will have:

✅ User registration and login  
✅ JWT token authentication  
✅ Protected API endpoints  
✅ User-specific data isolation  
✅ Frontend integration ready  

**Time invested:** 4-6 hours  
**Security improvement:** 🚨 Critical → ✅ Good  
**Production readiness:** 35% → 60%  

**You're now ready to support multiple users! 🎉**
