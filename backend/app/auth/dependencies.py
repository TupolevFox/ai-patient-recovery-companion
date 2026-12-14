from dataclasses import dataclass
from hmac import compare_digest
from typing import Annotated, Literal
from fastapi import Depends, Header, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False)

@dataclass(frozen=True)
class Identity:
    subject: str

# Replace this dependency with verified provider claims before a patient pilot.
# The browser never selects a subject or receives the shared server token.
def current_identity(request: Request, credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> Identity:
    settings = request.app.state.settings
    if not settings.dev_auth_enabled:
        raise HTTPException(503, "Development identity is disabled.")
    if credentials is None or not compare_digest(credentials.credentials.encode("utf-8"), settings.dev_api_token.encode("utf-8")):
        raise HTTPException(401, "Authentication required.", headers={"WWW-Authenticate": "Bearer"})
    return Identity(subject="synthetic-patient-001")

Role = Literal["patient", "clinician"]

# Demo control only: the one synthetic user can act as either role to record provenance.
# This is not access control; real clinician/patient roles must come from verified identity claims.
def current_role(x_demo_role: Annotated[Role, Header()] = "patient") -> Role:
    return x_demo_role
