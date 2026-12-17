import random
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..auth import create_access_token, get_current_user, hash_password, verify_password
from ..database import get_db
from ..models import StudentProfile, User
from ..schemas import LoginInput, RegisterInput
from ..services.serializers import serialize_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])
AVATAR_COLORS = ["#6366f1", "#8b5cf6", "#0ea5e9", "#10b981", "#f59e0b", "#ec4899"]


@router.post("/register", status_code=status.HTTP_201_CREATED)
def register(payload: RegisterInput, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(status_code=409, detail="An account with this email already exists.")

    user = User(
        full_name=payload.fullName.strip(),
        email=email,
        password_hash=hash_password(payload.password),
        role="student",
        avatar_color=random.choice(AVATAR_COLORS),
    )
    db.add(user)
    db.flush()

    profile = StudentProfile(
        user_id=user.id,
        college=payload.college or "Lakshmi Narain College of Technology, Bhopal",
        branch=payload.branch or "CSE - AI & ML",
        semester=payload.semester or 6,
        graduation_year=payload.graduationYear or 2027,
        readiness_history=[
            {
                "date": datetime.now(timezone.utc).isoformat(),
                "readinessScore": 25,
                "targetRoleTitle": "Onboarding",
                "note": "Account Created",
            }
        ],
    )
    db.add(profile)
    db.commit()
    db.refresh(user)

    return {"token": create_access_token(user), "user": serialize_user(user)}


@router.post("/login")
def login(payload: LoginInput, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    user = db.query(User).filter(User.email == email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password.")

    return {"token": create_access_token(user), "user": serialize_user(user)}


@router.get("/me")
def get_me(current_user: User = Depends(get_current_user)):
    return {"user": serialize_user(current_user)}
