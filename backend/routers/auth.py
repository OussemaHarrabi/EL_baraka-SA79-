"""
Authentication Router - Google OAuth
All text responses in Tunisian Arabic
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional

from database import get_db
from models import User, UserPreference
from services.auth_service import (
    create_access_token,
    decode_access_token,
    verify_google_token
)

router = APIRouter()

# OAuth2 scheme for token authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/google/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
) -> User:
    """
    Get current authenticated user from JWT token
    
    This dependency is used to protect all endpoints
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


# Optional auth - for endpoints that work with or without login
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


@router.post("/google/login")
async def google_login(
    google_token: str,
    db: Session = Depends(get_db)
):
    """
    Login or register with Google OAuth
    
    Frontend sends Google ID token, backend verifies and creates/updates user
    
    Request body:
    {
        "google_token": "eyJhbGciOiJSUzI1NiIsImtpZCI6..."
    }
    
    Response:
    {
        "access_token": "...",
        "token_type": "bearer",
        "user": {...},
        "message_tn": "مرحبا بيك!"
    }
    """
    # Verify Google token
    google_user = verify_google_token(google_token)
    
    if not google_user:
        raise HTTPException(
            status_code=400,
            detail="ما نجمناش نتأكدو من حساب Google متاعك"  # "Could not verify your Google account"
        )
    
    if not google_user.get("email_verified"):
        raise HTTPException(
            status_code=400,
            detail="لازم تأكد البريد الإلكتروني متاعك في Google"  # "You need to verify your email in Google"
        )
    
    # Check if user exists
    user = db.query(User).filter(User.google_id == google_user["google_id"]).first()
    
    if not user:
        # Check by email (in case user registered before)
        user = db.query(User).filter(User.email == google_user["email"]).first()
        
        if user:
            # Update with Google ID
            user.google_id = google_user["google_id"]
            user.picture = google_user.get("picture")
        else:
            # Create new user
            user = User(
                email=google_user["email"],
                full_name=google_user["name"],
                google_id=google_user["google_id"],
                picture=google_user.get("picture"),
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
                field_name="الحقل متاعي",  # "My Field"
                crop_type="tomatoes"
            )
            db.add(default_prefs)
            db.commit()
            
            is_new_user = True
    else:
        is_new_user = False
    
    # Update last login
    user.last_login = datetime.utcnow()
    
    # Update profile picture if changed
    if google_user.get("picture") and user.picture != google_user.get("picture"):
        user.picture = google_user.get("picture")
    
    db.commit()
    db.refresh(user)
    
    # Generate JWT token
    access_token = create_access_token(data={"sub": user.id})
    
    # Tunisian welcome message
    if is_new_user:
        message_tn = f"مرحبا بيك يا {user.full_name}! حسابك تصنع بنجاح 🎉"  # "Welcome! Your account was created successfully"
    else:
        message_tn = f"أهلا وسهلا يا {user.full_name}! 👋"  # "Welcome back!"
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": user.full_name,
            "picture": user.picture,
            "language": user.language,
            "is_new_user": is_new_user
        },
        "message_tn": message_tn
    }


@router.get("/me")
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Get current user information
    
    Requires authentication
    
    Response in Tunisian Arabic
    """
    return {
        "id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "picture": current_user.picture,
        "language": current_user.language,
        "is_verified": current_user.is_verified,
        "created_at": current_user.created_at.isoformat(),
        "last_login": current_user.last_login.isoformat() if current_user.last_login else None,
        "message_tn": "معلومات الحساب متاعك"  # "Your account information"
    }


@router.put("/me")
async def update_current_user(
    full_name: Optional[str] = None,
    language: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update current user information
    
    Request body:
    {
        "full_name": "الاسم الجديد",
        "language": "tn"
    }
    """
    if full_name:
        current_user.full_name = full_name
    if language and language in ["tn", "ar", "fr", "en"]:
        current_user.language = language
    
    db.commit()
    db.refresh(current_user)
    
    return {
        "message_tn": "المعلومات تبدلت بنجاح ✅",  # "Information updated successfully"
        "user": {
            "id": current_user.id,
            "full_name": current_user.full_name,
            "language": current_user.language
        }
    }


@router.post("/logout")
async def logout(current_user: User = Depends(get_current_user)):
    """
    Logout (client-side token deletion)
    
    Returns Tunisian message
    """
    return {
        "message_tn": "خرجت من الحساب بنجاح. بسلامة! 👋",  # "Logged out successfully. Goodbye!"
        "action": "delete_token"
    }


@router.delete("/me")
async def delete_account(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Delete user account (soft delete - deactivate)
    
    Returns Tunisian message
    """
    # Soft delete - just deactivate
    current_user.is_active = False
    db.commit()
    
    return {
        "message_tn": "الحساب متاعك تحذف. نتمناو نشوفوك مرة أخرى 😢",  # "Your account was deleted. Hope to see you again"
        "action": "delete_token"
    }
