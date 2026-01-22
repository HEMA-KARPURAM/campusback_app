from fastapi import APIRouter, HTTPException, Depends, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext
import re

from database import SessionLocal
from models import User
from schemas import SignupRequest, SigninRequest

router = APIRouter(prefix="/api/auth", tags=["Authentication"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ---------- DB Dependency ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------- Helpers ----------
def validate_reg_no(reg_no: str):
    pattern = r"^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{10}$"
    if not re.match(pattern, reg_no):
        raise HTTPException(
            status_code=400,
            detail="reg_no must be 10 characters with letters and numbers"
        )


# ---------- SIGNUP ----------
@router.post("/signup", status_code=status.HTTP_201_CREATED)
def signup(data: SignupRequest, db: Session = Depends(get_db)):

    if data.password != data.confirm_password:
        raise HTTPException(400, "Passwords do not match")

    hashed_password = pwd_context.hash(data.password[:72])

    # STUDENT
    if data.role == "student":
        if not data.reg_no:
            raise HTTPException(400, "reg_no is required for student")
        validate_reg_no(data.reg_no)

        existing = db.query(User).filter(User.reg_no == data.reg_no).first()
        if existing:
            raise HTTPException(400, "Student already exists")

        user = User(
            role="student",
            reg_no=data.reg_no,
            email=data.email,
            password=hashed_password
        )

    # LECTURER / ADMIN
    elif data.role in ["lecturer", "admin"]:
        if not data.email:
            raise HTTPException(400, "Email is required")

        existing = db.query(User).filter(User.email == data.email).first()
        if existing:
            raise HTTPException(400, "User already exists")

        user = User(
            role=data.role,
            email=data.email,
            password=hashed_password
        )

    else:
        raise HTTPException(400, "Invalid role")

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"message": "Signup successful", "role": user.role}


# ---------- SIGNIN ----------
@router.post("/signin")
def signin(data: SigninRequest, db: Session = Depends(get_db)):

    # STUDENT LOGIN
    if data.role == "student":
        if not data.reg_no:
            raise HTTPException(400, "reg_no is required")

        user = db.query(User).filter(User.reg_no == data.reg_no).first()

    # STAFF LOGIN
    elif data.role in ["lecturer", "admin"]:
        if not data.email:
            raise HTTPException(400, "Email is required")

        user = db.query(User).filter(User.email == data.email).first()

    else:
        raise HTTPException(400, "Invalid role")

    if not user or not pwd_context.verify(data.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return {
        "message": "Login successful",
        "role": user.role,
        "user_id": user.id
    }
