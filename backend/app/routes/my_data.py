"""Your data: download everything stored for you, or delete all of it. Only ever the caller's own rows."""
from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.encoders import jsonable_encoder
from sqlalchemy import delete, select
from sqlalchemy.orm import Session
from app.auth.dependencies import Identity, Role, current_identity, current_role
from app.database import get_session
from app.models.care import CheckIn, ClinicianInstruction, Diagnosis, Medication, PatientContext, RecoveryPlan, TaskCheck
from app.models.patient import PatientProfile, utc_now
from app.routes.care import commit

router = APIRouter(prefix="/my-data", tags=["my data"])

# Parents before children; deletion runs in reverse so it works where cascades aren't enforced (SQLite).
TABLES = {"profile": PatientProfile, "context": PatientContext, "diagnoses": Diagnosis, "medications": Medication,
          "instructions": ClinicianInstruction, "recovery_plans": RecoveryPlan, "task_checks": TaskCheck, "check_ins": CheckIn}

def rows(session: Session, model, subject: str) -> list[dict]:
    found = session.scalars(select(model).where(model.owner_subject == subject).order_by(model.created_at))
    return [{c.name: getattr(row, c.name) for c in model.__table__.columns if c.name != "owner_subject"} for row in found]

@router.get("")
def export_data(session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    # shortcut: everything in one response; stream it if check-in histories grow large.
    return jsonable_encoder({"exported_at": utc_now(), "records": {name: rows(session, model, identity.subject) for name, model in TABLES.items()}})

@router.delete("", status_code=204)
def delete_data(session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
    # The patient's own erasure request, so it includes clinician-entered records; the demo clinician role can't trigger it.
    if role != "patient":
        raise HTTPException(403, "Only the patient can delete all their data.")
    for model in reversed(TABLES.values()):
        session.execute(delete(model).where(model.owner_subject == identity.subject))
    commit(session)
    return Response(status_code=204)
