from datetime import date, timedelta
import pytest
from conftest import auth
from app.content import library

TODAY = date.today()
START = (TODAY - timedelta(days=3)).isoformat()
DOC = library()["hypertension"]

def start(client, **extra):
    return client.post("/plans", json={"condition_id": "hypertension", "started_on": START, **extra}, headers=auth())

def tick(client, key, done=True, on=TODAY):
    return client.put("/plans/hypertension/checks", json={"task_key": key, "done_on": on.isoformat(), "done": done}, headers=auth())

@pytest.fixture
def plan(client):
    client.post("/diagnoses", json={"condition_id": "hypertension"}, headers=auth("clinician"))
    client.post("/instructions", json={"text": "General note."}, headers=auth())
    client.post("/instructions", json={"text": "Recheck blood pressure in 4 weeks.", "condition_id": "hypertension"}, headers=auth("clinician"))
    client.post("/instructions", json={"text": "Diabetes only.", "condition_id": "type_2_diabetes"}, headers=auth("clinician"))
    response = start(client)
    assert response.status_code == 201
    return response.json()

def test_plan_needs_a_recorded_diagnosis(client):
    response = start(client)
    assert response.status_code == 422 and "Care details" in response.json()["detail"][0]["msg"]

def test_plan_is_built_from_stored_content(client, plan):
    assert plan["current_stage"] == 0 and plan["framing"] == "management" and plan["review_status"] == "unreviewed"
    assert [s["stage"] for s in plan["stages"]] == [s.stage for s in DOC.sections.timeline]
    assert {h["level"] for h in plan["get_help"]} == {"clinician", "emergency"}
    daily = [t for t in plan["tasks"] if t["kind"] == "daily"]
    assert [t["text"] for t in daily] == [x.action for x in DOC.sections.do_avoid]
    once = [t["text"] for t in plan["tasks"] if t["kind"] == "once"]
    # Care team first (clinician-entered before patient-entered), other conditions' instructions excluded, then library checkpoints.
    assert once == ["Recheck blood pressure in 4 weeks.", "General note."] + [x.text for x in DOC.sections.support]
    assert start(client).status_code == 409
    assert client.get("/plans", headers=auth()).json() == [{"condition_id": "hypertension", "started_on": START, "current_stage": 0}]

def test_patient_sets_stage_and_start_date(client, plan):
    response = client.put("/plans/hypertension", json={"started_on": START, "current_stage": 2}, headers=auth())
    assert response.status_code == 200 and response.json()["current_stage"] == 2
    assert client.put("/plans/hypertension", json={"started_on": START, "current_stage": len(DOC.sections.timeline)}, headers=auth()).status_code == 422
    future = (TODAY + timedelta(days=1)).isoformat()
    assert client.put("/plans/hypertension", json={"started_on": future, "current_stage": 0}, headers=auth()).status_code == 422
    assert client.put("/plans/type_2_diabetes", json={"started_on": START, "current_stage": 0}, headers=auth()).status_code == 404

def test_ticking_tasks(client, plan):
    assert tick(client, "daily:0").status_code == 204
    assert tick(client, "daily:0").status_code == 204  # idempotent
    assert tick(client, "daily:1", on=TODAY - timedelta(days=1)).status_code == 204
    instruction = next(t["key"] for t in plan["tasks"] if t["source"] == "care_team")
    assert tick(client, instruction).status_code == 204
    checks = client.get("/plans/hypertension", headers=auth()).json()["checks"]
    assert sorted((c["task_key"], c["done_on"]) for c in checks) == sorted([
        ("daily:0", TODAY.isoformat()), ("daily:1", (TODAY - timedelta(days=1)).isoformat()), (instruction, TODAY.isoformat())])
    assert tick(client, "daily:0", done=False).status_code == 204
    assert len(client.get("/plans/hypertension", headers=auth()).json()["checks"]) == 2

@pytest.mark.parametrize("key, on", [
    ("daily:99", TODAY),  # no such item
    ("once:support:99", TODAY),
    ("once:instruction:00000000-0000-0000-0000-000000000000", TODAY),
    ("weekly:1", TODAY),  # not a task key
    ("daily:0", TODAY + timedelta(days=1)),  # future
    ("daily:0", TODAY - timedelta(days=4)),  # before the plan started
])
def test_invalid_checks(client, plan, key, on):
    assert tick(client, key, on=on).status_code == 422

def test_instruction_for_another_condition_is_not_a_task(client, plan):
    other = next(i["id"] for i in client.get("/instructions", headers=auth()).json() if i["condition_id"] == "type_2_diabetes")
    assert tick(client, f"once:instruction:{other}").status_code == 422

def test_deleting_a_plan_removes_its_checks(client, plan):
    tick(client, "daily:0")
    assert client.delete("/plans/hypertension", headers=auth()).status_code == 204
    assert client.get("/plans/hypertension", headers=auth()).status_code == 404
    assert start(client).json()["checks"] == []

@pytest.mark.parametrize("method, path", [("GET", "/plans"), ("POST", "/plans"), ("GET", "/plans/hypertension"), ("PUT", "/plans/hypertension"),
                                          ("DELETE", "/plans/hypertension"), ("PUT", "/plans/hypertension/checks")])
def test_plans_require_authentication(client, method, path):
    assert client.request(method, path).status_code == 401
