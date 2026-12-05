from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth.dependencies import Identity, current_identity
from app.database import get_session
from app.models.patient import PatientProfile
from app.schemas.patient import ProfileInput, ProfileOutput
router = APIRouter(prefix="/profiles", tags=["profiles"])

def owned_profile(session, identity):
    return session.scalar(select(PatientProfile).where(PatientProfile.owner_subject == identity.subject))

@router.get("/me", response_model=ProfileOutput)
def get_profile(session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    profile = owned_profile(session, identity)
    if profile is None:
        raise HTTPException(404, "Profile not created yet.")
    return profile

@router.put("/me", response_model=ProfileOutput)
def save_profile(data: ProfileInput, session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    profile = owned_profile(session, identity)
    if profile is None:
        profile = PatientProfile(owner_subject=identity.subject, display_name=data.display_name)
        session.add(profile)
    else:
        profile.display_name = data.display_name
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "Profile changed in another request. Please retry.") from None
    session.refresh(profile)
    return profile
