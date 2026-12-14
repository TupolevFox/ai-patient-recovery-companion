from typing import get_args
import pytest
from pydantic import ValidationError
from conftest import auth
from app.content import CONDITIONS_DIR, library, problems
from app.schemas.care import ConditionId
from app.schemas.content import ConditionDocument

def test_library_covers_every_condition_and_passes_checks():
    docs = library()
    assert set(docs) == set(get_args(ConditionId))
    assert {d.condition_id for d in docs.values() if d.framing == "management"} == {"type_2_diabetes", "hypertension"}
    for doc in docs.values():
        assert problems(doc, doc.framing) == []
        assert doc.review.status == "unreviewed"

def base():
    return ConditionDocument.model_validate_json((CONDITIONS_DIR / "hypertension.json").read_text()).model_dump()

def first(section, field, value):
    def change(data):
        data["sections"][section][0][field] = value
        return data
    return change

UNSAFE = [
    ("unknown citation", first("body", "cite", ["s9"])),
    ("changes a medication", first("support", "text", "Stop taking your medicine once you feel well.")),
    ("changes a medication", first("do_avoid", "why", "Your dose may need increasing.")),
    ("names a dose or schedule", first("do_avoid", "action", "Take 50 mg with food.")),
    ("names a dose or schedule", first("do_avoid", "action", "Take it twice a day.")),
    ("calls a symptom normal or safe", first("symptoms", "why", "This is completely normal.")),
    ("calls a symptom normal or safe", first("changes", "text", "A headache is safe to ignore.")),
    ("recovery end date", first("timeline", "factors", "Most people are fully recovered by six months.")),
    ("no emergency entry", lambda d: {**d, "sections": {**d["sections"], "get_help": [h for h in d["sections"]["get_help"] if h["level"] != "emergency"]}}),
    ("duplicate ids", lambda d: {**d, "sources": d["sources"] + d["sources"][:1]}),
]

@pytest.mark.parametrize("expected, change", UNSAFE)
def test_checks_reject_unsafe_content(expected, change):
    doc = ConditionDocument.model_validate(change(base()))
    assert any(expected in problem for problem in problems(doc, doc.framing))

@pytest.mark.parametrize("change", [
    first("body", "cite", []),
    first("do_avoid", "category", "dosing"),
    lambda d: {**d, "sections": {k: v for k, v in d["sections"].items() if k != "get_help"}},
    lambda d: {**d, "review": {"status": "approved"}},
])
def test_schema_rejects_uncited_or_incomplete_content(change):
    with pytest.raises(ValidationError):
        ConditionDocument.model_validate(change(base()))

def test_conditions_api(client):
    response = client.get("/conditions", headers=auth())
    assert response.status_code == 200
    assert len(response.json()) == 5 and {c["review_status"] for c in response.json()} == {"unreviewed"}
    response = client.get("/conditions/hypertension", headers=auth())
    assert response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    assert {h["level"] for h in response.json()["sections"]["get_help"]} == {"clinician", "emergency"}
    assert client.get("/conditions/influenza", headers=auth()).status_code == 404

@pytest.mark.parametrize("path", ["/conditions", "/conditions/hypertension"])
def test_conditions_require_authentication(client, path):
    assert client.get(path).status_code == 401
