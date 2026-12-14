from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_, select
from sqlalchemy.orm import Session
from app.auth.dependencies import Identity, current_identity
from app.content import library
from app.content.personal import Patient, warnings
from app.database import get_session
from app.models.care import ClinicianInstruction, Diagnosis, Medication, PatientContext
from app.schemas.care import InstructionOutput
from app.schemas.content import ConditionDocument, ConditionSummary, Personal

router = APIRouter(prefix="/conditions", tags=["conditions"], dependencies=[Depends(current_identity)])

def stored(condition_id: str) -> ConditionDocument:
    doc = library().get(condition_id)
    if doc is None:
        raise HTTPException(404, "Not in the condition library.")
    return doc

@router.get("", response_model=list[ConditionSummary])
def list_conditions():
    return [ConditionSummary(condition_id=d.condition_id, title=d.title, framing=d.framing, review_status=d.review.status) for d in library().values()]

@router.get("/{condition_id}", response_model=ConditionDocument)
def get_condition(condition_id: str):
    return stored(condition_id)

@router.get("/{condition_id}/personal", response_model=Personal)
def get_personal(condition_id: str, session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    stored(condition_id)
    owner = identity.subject
    context = session.scalar(select(PatientContext).where(PatientContext.owner_subject == owner))
    patient = Patient(
        conditions=frozenset(session.scalars(select(Diagnosis.condition_id).where(Diagnosis.owner_subject == owner))),
        medications=tuple(session.scalars(select(Medication.name).where(Medication.owner_subject == owner))),
        other_conditions=(context and context.other_conditions) or "",
        allergies=(context and context.allergies) or "",
        pregnant=bool(context and context.pregnancy == "yes"),
    )
    rows = session.scalars(select(ClinicianInstruction).where(ClinicianInstruction.owner_subject == owner, or_(ClinicianInstruction.condition_id == condition_id, ClinicianInstruction.condition_id.is_(None)))).all()
    rows = sorted(rows, key=lambda r: (r.provenance != "clinician_entered", r.created_at))  # clinician-entered first
    return Personal(condition_id=condition_id, recorded=condition_id in patient.conditions,
                    instructions=[InstructionOutput.model_validate(r) for r in rows], warnings=warnings(patient, condition_id, library()))
