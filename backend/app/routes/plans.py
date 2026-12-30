"""Recovery plans: the stored timeline and advice as stages and tasks.

The app never computes a stage or a date from the timeline's free-text ranges: the patient
chooses their stage, and the only arithmetic is days since the start date they entered.
"""
from datetime import date, timedelta
from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy import delete, or_, select
from sqlalchemy.orm import Session
from app.auth.dependencies import Identity, Role, current_identity, current_role
from app.content import library
from app.database import get_session
from app.models.care import ClinicianInstruction, Diagnosis, RecoveryPlan, TaskCheck
from app.routes.care import commit
from app.schemas.plan import Check, CheckInput, PlanCreate, PlanInput, PlanOutput, PlanSummary, Task

router = APIRouter(prefix="/plans", tags=["plans"])
HISTORY_DAYS = 14  # daily ticks returned; enough for the week view

def invalid(field: str, message: str):
    raise HTTPException(422, [{"loc": ["body", field], "msg": message, "type": "value_error"}])

def owned_plan(session: Session, identity: Identity, condition_id: str) -> RecoveryPlan:
    plan = session.scalar(select(RecoveryPlan).where(RecoveryPlan.owner_subject == identity.subject, RecoveryPlan.condition_id == condition_id))
    if plan is None:
        raise HTTPException(404, "No plan for this condition.")
    return plan

def tasks(session: Session, plan: RecoveryPlan) -> list[Task]:
    doc = library()[plan.condition_id]
    instructions = session.scalars(select(ClinicianInstruction).where(
        ClinicianInstruction.owner_subject == plan.owner_subject,
        or_(ClinicianInstruction.condition_id == plan.condition_id, ClinicianInstruction.condition_id.is_(None)))).all()
    instructions = sorted(instructions, key=lambda r: (r.provenance != "clinician_entered", r.created_at))  # clinician-entered first
    return ([Task(key=f"daily:{i}", kind="daily", text=x.action, detail=x.why, category=x.category, source="library") for i, x in enumerate(doc.sections.do_avoid)]
            + [Task(key=f"once:instruction:{r.id}", kind="once", text=r.text, source="care_team", provenance=r.provenance) for r in instructions]
            + [Task(key=f"once:support:{i}", kind="once", text=x.text, source="library") for i, x in enumerate(doc.sections.support)])

def output(session: Session, plan: RecoveryPlan) -> PlanOutput:
    doc = library()[plan.condition_id]
    since = date.today() - timedelta(days=HISTORY_DAYS)
    checks = session.scalars(select(TaskCheck).where(TaskCheck.plan_id == plan.id, or_(TaskCheck.task_key.like("once:%"), TaskCheck.done_on >= since))).all()
    return PlanOutput(condition_id=plan.condition_id, started_on=plan.started_on, current_stage=plan.current_stage, title=doc.title, framing=doc.framing,
                      review_status=doc.review.status, stages=doc.sections.timeline, tasks=tasks(session, plan),
                      checks=[Check(task_key=c.task_key, done_on=c.done_on) for c in checks], get_help=doc.sections.get_help)

def apply(plan: RecoveryPlan, data: PlanInput):
    if data.current_stage >= len(library()[plan.condition_id].sections.timeline):
        invalid("current_stage", "That stage isn't in this plan.")
    plan.started_on, plan.current_stage = data.started_on, data.current_stage

@router.get("", response_model=list[PlanSummary])
def list_plans(session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    return session.scalars(select(RecoveryPlan).where(RecoveryPlan.owner_subject == identity.subject).order_by(RecoveryPlan.created_at)).all()

@router.post("", response_model=PlanOutput, status_code=201)
def start_plan(data: PlanCreate, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
    # Plans follow a diagnosis the user recorded; the companion never decides one applies.
    if session.scalar(select(Diagnosis).where(Diagnosis.owner_subject == identity.subject, Diagnosis.condition_id == data.condition_id)) is None:
        invalid("condition_id", "Record this diagnosis in Care details first.")
    plan = RecoveryPlan(owner_subject=identity.subject, condition_id=data.condition_id, provenance=f"{role}_entered")
    apply(plan, data)
    session.add(plan)
    commit(session)
    return output(session, plan)

@router.get("/{condition_id}", response_model=PlanOutput)
def get_plan(condition_id: str, session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    return output(session, owned_plan(session, identity, condition_id))

@router.put("/{condition_id}", response_model=PlanOutput)
def update_plan(condition_id: str, data: PlanInput, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
    plan = owned_plan(session, identity, condition_id)
    apply(plan, data)
    plan.provenance = f"{role}_entered"
    commit(session)
    return output(session, plan)

@router.delete("/{condition_id}", status_code=204)
def delete_plan(condition_id: str, session: Session = Depends(get_session), identity: Identity = Depends(current_identity)):
    plan = owned_plan(session, identity, condition_id)
    session.execute(delete(TaskCheck).where(TaskCheck.plan_id == plan.id))  # explicit: SQLite does not enforce the cascade by default
    session.delete(plan)
    commit(session)
    return Response(status_code=204)

@router.put("/{condition_id}/checks", status_code=204)
def set_check(condition_id: str, data: CheckInput, session: Session = Depends(get_session), identity: Identity = Depends(current_identity), role: Role = Depends(current_role)):
    plan = owned_plan(session, identity, condition_id)
    if data.task_key not in {t.key for t in tasks(session, plan)}:
        invalid("task_key", "That task isn't in this plan.")
    if data.done_on < plan.started_on:
        invalid("done_on", "Date is before the plan started.")
    existing = session.scalar(select(TaskCheck).where(TaskCheck.plan_id == plan.id, TaskCheck.task_key == data.task_key, TaskCheck.done_on == data.done_on))
    if data.done and existing is None:
        session.add(TaskCheck(owner_subject=identity.subject, plan_id=plan.id, task_key=data.task_key, done_on=data.done_on, provenance=f"{role}_entered"))
    elif not data.done and existing is not None:
        session.delete(existing)
    commit(session)
    return Response(status_code=204)
