from pydantic import BaseModel, EmailStr
from typing import Optional

class SignupRequest(BaseModel):
    role: str
    reg_no: Optional[str] = None
    email: EmailStr
    password: str
    confirm_password: str

class SigninRequest(BaseModel):
    role: str
    reg_no: Optional[str] = None
    email: Optional[EmailStr] = None
    password: str
