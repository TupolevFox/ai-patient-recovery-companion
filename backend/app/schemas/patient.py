from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field

class ProfileInput(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)
    display_name: str = Field(min_length=1, max_length=80)

class ProfileOutput(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    display_name: str
    created_at: datetime
    updated_at: datetime
    provenance: str = "patient_entered"
