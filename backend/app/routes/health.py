from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from app.database import get_session
router = APIRouter(tags=["health"])

@router.get("/health")
def health():
    return {"status": "ok", "mode": "synthetic-only"}

@router.get("/ready")
def ready(session: Session = Depends(get_session)):
    try:
        session.execute(text("SELECT id FROM patient_profiles LIMIT 1"))
    except SQLAlchemyError:
        raise HTTPException(503, "Database or migrations unavailable.") from None
    return {"status": "ready"}
