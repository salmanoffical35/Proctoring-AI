from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.api.deps import get_current_user
from app.core.security import hash_password, verify_password, create_access_token
from app.db.session import get_db
from app.models.models import User, ExamSession, AlertLog
from app.schemas.schemas import UserCreate, UserOut, LoginForm, Token, ExamCreate, ExamOut, AlertOut
from app.services.ai_proctor import analyze_frame

router = APIRouter()

@router.post("/auth/register", response_model=UserOut)
def register(data: UserCreate, db: Session = Depends(get_db)):
    if db.query(User).filter(User.email == data.email).first():
        raise HTTPException(400, "Email already exists")
    user = User(name=data.name, email=data.email, hashed_password=hash_password(data.password), role=data.role)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user

@router.post("/auth/login", response_model=Token)
def login(data: LoginForm, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == data.email).first()
    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(401, "Invalid credentials")
    return {"access_token": create_access_token(user.email), "token_type": "bearer"}

@router.post("/exam/start", response_model=ExamOut)
def start_exam(data: ExamCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    exam = ExamSession(user_id=user.id, exam_name=data.exam_name)
    db.add(exam)
    db.commit()
    db.refresh(exam)
    return exam

@router.post("/exam/{session_id}/frame")
def process_frame(session_id: int, payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.query(ExamSession).filter(ExamSession.id == session_id, ExamSession.user_id == user.id).first()
    if not session:
        raise HTTPException(404, "Session not found")
    result = analyze_frame(payload["frame"])
    session.risk_score = min(100.0, session.risk_score + result.risk_delta * 100)

    for alert in result.alerts:
        db.add(AlertLog(session_id=session.id, alert_type=alert["type"], confidence=alert["confidence"], details=alert["details"]))
    db.commit()
    return {"risk_score": session.risk_score, "alerts": result.alerts}

@router.post("/exam/{session_id}/end")
def end_exam(session_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    session = db.query(ExamSession).filter(ExamSession.id == session_id, ExamSession.user_id == user.id).first()
    if not session:
        raise HTTPException(404, "Session not found")
    session.ended_at = datetime.utcnow()
    db.commit()
    return {"message": "Exam ended"}

@router.get("/admin/alerts", response_model=list[AlertOut])
def list_alerts(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "admin":
        raise HTTPException(403, "Admin only")
    return db.query(AlertLog).order_by(AlertLog.created_at.desc()).limit(500).all()
