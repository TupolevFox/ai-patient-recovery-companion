from datetime import date
from typing import Annotated, Literal
from pydantic import BaseModel, Field
from app.schemas.care import ConditionId, PastDate, Strict
from app.schemas.content import Help, Stage

TaskKey = Annotated[str, Field(pattern=r"^(daily:\d{1,2}|once:support:\d{1,2}|once:instruction:[0-9a-f-]{36})$")]

class PlanInput(Strict):
    started_on: PastDate
    current_stage: int = Field(0, ge=0, le=20)  # the patient's own choice; validated against the stage count

class PlanCreate(PlanInput):
    condition_id: ConditionId

class CheckInput(Strict):
    task_key: TaskKey
    done_on: PastDate
    done: bool

class PlanSummary(BaseModel):
    condition_id: ConditionId
    started_on: date
    current_stage: int

class Task(BaseModel):
    key: str
    kind: Literal["daily", "once"]
    text: str
    detail: str | None = None
    category: str | None = None
    source: Literal["library", "care_team"]
    provenance: Literal["clinician_entered", "patient_entered"] | None = None

class Check(BaseModel):
    task_key: str
    done_on: date

class PlanOutput(PlanSummary):
    title: str
    framing: Literal["recovery", "management"]
    review_status: Literal["unreviewed", "clinician_reviewed"]
    stages: list[Stage]
    tasks: list[Task]
    checks: list[Check]
    get_help: list[Help]  # always returned so the plan never hides red flags
