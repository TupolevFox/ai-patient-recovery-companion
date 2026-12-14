from fastapi import APIRouter, Depends, HTTPException
from app.auth.dependencies import current_identity
from app.content import library
from app.schemas.content import ConditionDocument, ConditionSummary

router = APIRouter(prefix="/conditions", tags=["conditions"], dependencies=[Depends(current_identity)])

@router.get("", response_model=list[ConditionSummary])
def list_conditions():
    return [ConditionSummary(condition_id=d.condition_id, title=d.title, framing=d.framing, review_status=d.review.status) for d in library().values()]

@router.get("/{condition_id}", response_model=ConditionDocument)
def get_condition(condition_id: str):
    doc = library().get(condition_id)
    if doc is None:
        raise HTTPException(404, "Not in the condition library.")
    return doc
