from datetime import date, datetime
from typing import Annotated, Literal
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

# Version 1 library ids; see docs/content-library.md.
ConditionId = Literal["iron_deficiency_anemia", "type_2_diabetes", "hypertension", "pneumonia_community_home", "appendectomy_laparoscopic"]

def _not_future(value: date) -> date:
    if value > date.today():
        raise ValueError("Date cannot be in the future.")
    return value

PastDate = Annotated[date, AfterValidator(_not_future)]

def bounded(max_length: int):
    return Annotated[str, Field(min_length=1, max_length=max_length)]

class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

class Entry(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    provenance: Literal["clinician_entered", "patient_entered"]
    created_at: datetime
    updated_at: datetime

class DiagnosisInput(Strict):
    condition_id: ConditionId
    diagnosed_on: PastDate | None = None
    severity_or_stage: bounded(80) | None = None

class MedicationInput(Strict):
    name: bounded(120)
    dose: bounded(80)
    schedule: bounded(120)
    started_on: PastDate | None = None

class InstructionInput(Strict):
    text: bounded(1500)
    condition_id: ConditionId | None = None

class ContextInput(Strict):
    age_range: Literal["under_18", "18_39", "40_64", "65_plus"] | None = None
    sex: Literal["female", "male", "intersex", "prefer_not_to_say"] | None = None
    pregnancy: Literal["yes", "no", "not_applicable"] | None = None
    other_conditions: bounded(300) | None = None
    allergies: bounded(300) | None = None

class DiagnosisOutput(Entry, DiagnosisInput): pass
class MedicationOutput(Entry, MedicationInput): pass
class InstructionOutput(Entry, InstructionInput): pass
class ContextOutput(Entry, ContextInput): pass
