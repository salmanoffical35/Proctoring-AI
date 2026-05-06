from datetime import datetime
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str
    role: str = "student"


class UserOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class LoginForm(BaseModel):
    email: EmailStr
    password: str


class ExamCreate(BaseModel):
    exam_name: str


class ExamOut(BaseModel):
    id: int
    exam_name: str
    user_id: int
    started_at: datetime
    risk_score: float

    class Config:
        from_attributes = True


class AlertOut(BaseModel):
    id: int
    session_id: int
    alert_type: str
    confidence: float
    details: str
    created_at: datetime

    class Config:
        from_attributes = True
