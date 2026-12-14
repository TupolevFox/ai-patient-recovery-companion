from datetime import date, timedelta
import pytest
from app.auth.dependencies import Identity, current_identity
from conftest import auth

ENTRIES = {
    "diagnoses": ({"condition_id": "hypertension"}, {"condition_id": "hypertension", "severity_or_stage": "Stage 1"}),
    "medications": ({"name": "Demo med", "dose": "5 mg", "schedule": "Once daily"}, {"name": "Demo med", "dose": "10 mg", "schedule": "Once daily"}),
    "instructions": ({"text": "Walk 20 minutes daily."}, {"text": "Walk 30 minutes daily.", "condition_id": "type_2_diabetes"}),
}

@pytest.mark.parametrize("path", ENTRIES)
def test_entry_lifecycle_records_role_provenance(client, path):
    first, second = ENTRIES[path]
    assert client.get(f"/{path}", headers=auth()).json() == []
    created = client.post(f"/{path}", headers=auth(), json=first)
    assert created.status_code == 201
    assert created.json()["provenance"] == "patient_entered"
    assert "owner_subject" not in created.json()
    entry_id = created.json()["id"]
    updated = client.put(f"/{path}/{entry_id}", headers=auth("clinician"), json=second)
    assert updated.status_code == 200
    assert updated.json()["provenance"] == "clinician_entered"
    assert updated.json()["id"] == entry_id
    assert [e["id"] for e in client.get(f"/{path}", headers=auth()).json()] == [entry_id]
    assert client.delete(f"/{path}/{entry_id}", headers=auth("clinician")).status_code == 204
    assert client.get(f"/{path}", headers=auth()).json() == []

@pytest.mark.parametrize("path", ENTRIES)
def test_patient_cannot_change_clinician_entries(client, path):
    first, second = ENTRIES[path]
    entry_id = client.post(f"/{path}", headers=auth("clinician"), json=first).json()["id"]
    assert client.put(f"/{path}/{entry_id}", headers=auth("patient"), json=second).status_code == 403
    assert client.delete(f"/{path}/{entry_id}", headers=auth("patient")).status_code == 403
    assert client.get(f"/{path}", headers=auth()).json()[0]["provenance"] == "clinician_entered"

def test_duplicate_diagnosis_conflicts(client):
    assert client.post("/diagnoses", headers=auth(), json={"condition_id": "hypertension"}).status_code == 201
    assert client.post("/diagnoses", headers=auth(), json={"condition_id": "hypertension"}).status_code == 409

FUTURE = (date.today() + timedelta(days=1)).isoformat()

@pytest.mark.parametrize("path,data", [
    ("diagnoses", {"condition_id": "dengue"}),
    ("diagnoses", {"condition_id": "hypertension", "diagnosed_on": FUTURE}),
    ("diagnoses", {"condition_id": "hypertension", "provenance": "clinician_entered"}),
    ("diagnoses", {"condition_id": "hypertension", "owner_subject": "victim"}),
    ("medications", {"name": " ", "dose": "5 mg", "schedule": "Daily"}),
    ("medications", {"name": "Demo", "dose": "5 mg"}),
    ("medications", {"name": "Demo", "dose": "5 mg", "schedule": "Daily", "started_on": FUTURE}),
    ("instructions", {"text": "x" * 1501}),
    ("instructions", {"text": "Rest", "condition_id": "unknown"}),
])
def test_rejects_invalid_entries(client, path, data):
    assert client.post(f"/{path}", headers=auth(), json=data).status_code == 422

def test_rejects_unknown_role(client):
    response = client.post("/diagnoses", headers=auth("admin"), json={"condition_id": "hypertension"})
    assert response.status_code == 422

def test_context_save_and_provenance_rules(client):
    assert client.get("/context/me", headers=auth()).status_code == 404
    saved = client.put("/context/me", headers=auth(), json={"age_range": "40_64", "sex": "female", "pregnancy": "no", "allergies": "Penicillin"})
    assert saved.status_code == 200
    assert saved.json()["provenance"] == "patient_entered"
    assert client.get("/context/me", headers=auth()).json()["allergies"] == "Penicillin"
    assert client.put("/context/me", headers=auth("clinician"), json={"age_range": "40_64", "other_conditions": "Asthma"}).json()["provenance"] == "clinician_entered"
    assert client.put("/context/me", headers=auth("patient"), json={"age_range": "18_39"}).status_code == 403
    assert client.get("/context/me", headers=auth()).json()["allergies"] is None

@pytest.mark.parametrize("data", [{"age_range": "30"}, {"pregnancy": "maybe"}, {"allergies": "x" * 301}, {"diagnosis": "invented"}])
def test_context_rejects_invalid(client, data):
    assert client.put("/context/me", headers=auth(), json=data).status_code == 422

def test_identity_isolation(setup):
    app, client = setup
    app.dependency_overrides[current_identity] = lambda: Identity(subject="alice")
    entry_id = client.post("/medications", json=ENTRIES["medications"][0]).json()["id"]
    client.put("/context/me", json={"allergies": "Latex"})
    app.dependency_overrides[current_identity] = lambda: Identity(subject="bob")
    assert client.get("/medications").json() == []
    assert client.put(f"/medications/{entry_id}", json=ENTRIES["medications"][1]).status_code == 404
    assert client.delete(f"/medications/{entry_id}").status_code == 404
    assert client.get("/context/me").status_code == 404
    app.dependency_overrides.clear()

@pytest.mark.parametrize("method,path", [("get", "/diagnoses"), ("post", "/medications"), ("put", "/instructions/x"), ("delete", "/diagnoses/x"), ("get", "/context/me"), ("put", "/context/me")])
def test_requires_authentication(client, method, path):
    response = client.request(method.upper(), path, json={"condition_id": "hypertension"})
    assert response.status_code == 401
    assert response.headers["cache-control"] == "no-store"
