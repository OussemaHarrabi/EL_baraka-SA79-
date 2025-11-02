"""
Mock Authentication Router - Simple Name-Based Login
For hackathon demo purposes - no real Google OAuth needed
Just enter your name and start using the app!
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from pydantic import BaseModel

from database import get_db
from models import User, UserPreference
from services.auth_service import create_access_token, decode_access_token

router = APIRouter()


class LoginRequest(BaseModel):
    name: str

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth1/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user from JWT token
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="لازم تدخل للحساب باش تستعمل هذا",  # "You need to login to use this"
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
        raise HTTPException(
            status_code=400,
            detail="الحساب متاعك موقوف"  # "Your account is suspended"
        )
    
    return user


@router.post("/login")
async def quick_login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Simple mock login - just enter your name!
    
    No password, no Google OAuth, just a name.
    Perfect for hackathon demos.
    
    Request body:
    {
        "name": "Mabrouka"
    }
    
    Response:
    {
        "access_token": "...",
        "token_type": "bearer",
        "user": {...},
        "message_tn": "مرحبا بيك يا مبروكة! 👋"
    }
    """
    # Validate name
    name = request.name
    if not name or len(name.strip()) < 2:
        raise HTTPException(
            status_code=400,
            detail="لازم تكتب اسمك (على الأقل حرفين)"  # "You need to write your name (at least 2 letters)"
        )
    
    name = name.strip()
    
    # Generate email from name (for uniqueness)
    email = f"{name.lower().replace(' ', '_')}@wiempower.local"
    
    # Check if user exists
    user = db.query(User).filter(User.email == email).first()
    
    if not user:
        # Create new user
        user = User(
            email=email,
            full_name=name,
            google_id=None,  # No Google ID for mock auth
            picture=None,
            language="tn",
            is_verified=True
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        
        # Create default preferences
        default_prefs = UserPreference(
            user_id=user.id,
            auto_irrigation_enabled=False,
            require_approval=True,
            notify_on_irrigation=True,
            notify_on_alert=True,
            field_name="الحقل متاع " + name,  # "Field of [name]"
            crop_type="tomatoes"
        )
        db.add(default_prefs)
        db.commit()
        
        is_new_user = True
    else:
        is_new_user = False
    
    # Update last login
    user.last_login = datetime.utcnow()
    db.commit()
    db.refresh(user)
    
    # Generate JWT token
    access_token = create_access_token(data={"sub": user.id})
    
    # Tunisian welcome message
    if is_new_user:
        message_tn = f"مرحبا بيك يا {name}! حسابك تصنع بنجاح 🎉"  # "Welcome! Your account was created"
    else:
        message_tn = f"أهلا وسهلا يا {name}! 👋"  # "Welcome back!"
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "name": user.full_name,
            "email": user.email,
            "language": user.language,
            "is_new_user": is_new_user
        },
        "message_tn": message_tn
    }


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information
    """
    return {
        "id": current_user.id,
        "name": current_user.full_name,
        "email": current_user.email,
        "language": current_user.language,
        "created_at": current_user.created_at.isoformat(),
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
        "message_tn": f"أهلا يا {current_user.full_name}! 👋"
    }


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout (client-side token deletion)
    """
    return {
        "message_tn": f"بسلامة يا {current_user.full_name}! 👋",  # "Goodbye [name]!"
        "action": "delete_token"
    }


# Export the get_current_user dependency for use in other routers
__all__ = ["get_current_user", "router"]
