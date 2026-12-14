from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.auth.dependencies import Identity, Role, current_identity, current_role
from app.database import get_session
from app.models.care import ClinicianInstruction, Diagnosis, Medication, PatientContext
from app.schemas.care import (ContextInput, ContextOutput, DiagnosisInput, DiagnosisOutput, InstructionInput,
                              InstructionOutput, MedicationInput, MedicationOutput)

def commit(session: Session):
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(409, "This conflicts with an existing entry.") from None

def guard(row, role: Role):
    # Keeps clinician-entered data distinguishable: a patient cannot overwrite or remove it.
    if row.provenance == "clinician_entered" and role == "patient":
        raise HTTPException(403, "Entered by a clinician. Only a clinician can change it.")

def write(row, data, role: Role):
    guard(row, role)
    for key, value in data.model_dump().items():
        setattr(row, key, value)
    row.provenance = f"{role}_entered"

def entry_router(path: str, model, input_schema, output_schema):
    router = APIRouter(prefix=f"/{path}", tags=[path])

    def owned(session: Session, identity: Identity, entry_id: str):
        row = session.scalar(select(model).where(model.id == entry_id, model.owner_subject == identity.subject))
        if row is None:
            raise HTTPException(404, "Not found.")
        return row

    @router.get("", response_model=list[output_schema])
    def list_entries(session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
        return session.scalars(select(model).where(model.owner_subject == identity.subject).order_by(model.created_at)).all()

    @router.post("", response_model=output_schema, status_code=201)
    def add_entry(data: input_schema, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
        row = model(owner_subject=identity.subject, provenance=f"{role}_entered", **data.model_dump())
        session.add(row)
        commit(session)
        session.refresh(row)
        return row

    @router.put("/{entry_id}", response_model=output_schema)
    def update_entry(entry_id: str, data: input_schema, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
        row = owned(session, identity, entry_id)
        write(row, data, role)
        commit(session)
        session.refresh(row)
        return row

    @router.delete("/{entry_id}", status_code=204)
    def delete_entry(entry_id: str, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
        row = owned(session, identity, entry_id)
        guard(row, role)
        session.delete(row)
        commit(session)
        return Response(status_code=204)

    return router

diagnoses = entry_router("diagnoses", Diagnosis, DiagnosisInput, DiagnosisOutput)
medications = entry_router("medications", Medication, MedicationInput, MedicationOutput)
instructions = entry_router("instructions", ClinicianInstruction, InstructionInput, InstructionOutput)

context = APIRouter(prefix="/context", tags=["context"])

@context.get("/me", response_model=ContextOutput)
def get_context(session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    row = session.scalar(select(PatientContext).where(PatientContext.owner_subject == identity.subject))
    if row is None:
        raise HTTPException(404, "Context not recorded yet.")
    return row

@context.put("/me", response_model=ContextOutput)
def save_context(data: ContextInput, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
    row = session.scalar(select(PatientContext).where(PatientContext.owner_subject == identity.subject))
    if row is None:
        row = PatientContext(owner_subject=identity.subject, provenance=f"{role}_entered", **data.model_dump())
        session.add(row)
    else:
        write(row, data, role)
    commit(session)
    session.refresh(row)
    return row
