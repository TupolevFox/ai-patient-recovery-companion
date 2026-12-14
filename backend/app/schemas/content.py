"""Stored condition content format; see docs/content-library.md."""
from datetime import date, datetime
from typing import Annotated, Literal
from pydantic import Field
from app.schemas.care import ConditionId, InstructionOutput, Strict, bounded

Cites = Annotated[list[bounded(10)], Field(min_length=1)]

class Cited(Strict):
    cite: Cites

class Text(Cited):
    text: bounded(600)

class Symptom(Cited):
    symptom: bounded(120)
    why: bounded(600)

class DoAvoid(Cited):
    kind: Literal["do", "avoid"]
    category: Literal["diet", "activity", "habit", "medication_timing"]  # timing only, never dosing
    action: bounded(200)
    why: bounded(600)

class Stage(Cited):
    stage: bounded(120)
    range: bounded(80)
    factors: bounded(600)

class Help(Cited):
    level: Literal["clinician", "emergency"]
    text: bounded(300)

def items(model):
    return Annotated[list[model], Field(min_length=1)]

class Sections(Strict):
    body: items(Text)
    changes: items(Text)
    symptoms: items(Symptom)
    do_avoid: items(DoAvoid)
    timeline: items(Stage)
    support: items(Text)
    get_help: items(Help)

class Source(Strict):
    id: bounded(10)
    publisher: Literal["MedlinePlus", "NHS", "NICE"]
    title: bounded(200)
    url: Annotated[str, Field(pattern=r"^https://", max_length=300)]
    accessed: date

class Draft(Strict):
    """Sources plus the seven sections; the generator asks the model for the sections only."""
    sources: items(Source)
    sections: Sections

class Generator(Strict):
    model: bounded(60)
    script_version: bounded(40)

class Review(Strict):
    status: Literal["unreviewed", "clinician_reviewed"]
    reviewer: bounded(120) | None = None
    reviewed_at: date | None = None

class ConditionDocument(Draft):
    condition_id: ConditionId
    title: bounded(120)
    framing: Literal["recovery", "management"]
    version: int
    generated_at: datetime
    generator: Generator
    review: Review

class Ref(Strict):
    publisher: Literal["MedlinePlus", "NHS", "NICE"]
    title: str
    url: str

class PersonalWarning(Strict):
    rule: str
    text: str
    sources: list[Ref]
    flags: list[int]  # do_avoid indexes to mark "check with your clinician"

class Personal(Strict):
    condition_id: ConditionId
    recorded: bool
    instructions: list[InstructionOutput]  # clinician-entered first
    warnings: list[PersonalWarning]

class ConditionSummary(Strict):
    condition_id: ConditionId
    title: str
    framing: Literal["recovery", "management"]
    review_status: Literal["unreviewed", "clinician_reviewed"]
