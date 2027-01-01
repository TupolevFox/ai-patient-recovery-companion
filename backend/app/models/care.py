from datetime import date, datetime
from uuid import uuid4
from sqlalchemy import JSON, Date, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from app.database import Base
from app.models.patient import utc_now

class Owned:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=lambda: str(uuid4()))
    owner_subject: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    provenance: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

class Diagnosis(Owned, Base):
    __tablename__ = "diagnoses"
    __table_args__ = (UniqueConstraint("owner_subject", "condition_id"),)
    condition_id: Mapped[str] = mapped_column(String(40), nullable=False)
    diagnosed_on: Mapped[date | None] = mapped_column(Date)
    severity_or_stage: Mapped[str | None] = mapped_column(String(80))

class Medication(Owned, Base):
    __tablename__ = "medications"
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    dose: Mapped[str] = mapped_column(String(80), nullable=False)
    schedule: Mapped[str] = mapped_column(String(120), nullable=False)
    started_on: Mapped[date | None] = mapped_column(Date)

class ClinicianInstruction(Owned, Base):
    __tablename__ = "clinician_instructions"
    text: Mapped[str] = mapped_column(Text, nullable=False)
    condition_id: Mapped[str | None] = mapped_column(String(40))

class RecoveryPlan(Owned, Base):
    __tablename__ = "recovery_plans"
    __table_args__ = (UniqueConstraint("owner_subject", "condition_id"),)
    condition_id: Mapped[str] = mapped_column(String(40), nullable=False)
    started_on: Mapped[date] = mapped_column(Date, nullable=False)
    current_stage: Mapped[int] = mapped_column(Integer, nullable=False, default=0)  # chosen by the patient, never computed

class TaskCheck(Owned, Base):
    __tablename__ = "task_checks"
    __table_args__ = (UniqueConstraint("plan_id", "task_key", "done_on"),)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("recovery_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    # shortcut: keys index the stored content (e.g. "daily:2"); a content version that reorders items orphans old ticks, harmless but lost.
    task_key: Mapped[str] = mapped_column(String(80), nullable=False)
    done_on: Mapped[date] = mapped_column(Date, nullable=False)

class CheckIn(Owned, Base):
    __tablename__ = "check_ins"
    __table_args__ = (UniqueConstraint("plan_id", "day"),)
    plan_id: Mapped[str] = mapped_column(String(36), ForeignKey("recovery_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    day: Mapped[date] = mapped_column(Date, nullable=False)
    feeling: Mapped[int] = mapped_column(Integer, nullable=False)  # the patient's own 0-10 rating; never scored or compared to a threshold
    compared: Mapped[str | None] = mapped_column(String(10))
    # Stored as the text the patient saw, not content indexes, so history stays true if the content changes.
    symptoms: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    warning_signs: Mapped[list[dict]] = mapped_column(JSON, nullable=False, default=list)
    note: Mapped[str | None] = mapped_column(Text)

class PatientContext(Owned, Base):
    __tablename__ = "patient_context"
    __table_args__ = (UniqueConstraint("owner_subject"),)
    age_range: Mapped[str | None] = mapped_column(String(20))
    sex: Mapped[str | None] = mapped_column(String(20))
    pregnancy: Mapped[str | None] = mapped_column(String(20))
    other_conditions: Mapped[str | None] = mapped_column(String(300))
    allergies: Mapped[str | None] = mapped_column(String(300))
