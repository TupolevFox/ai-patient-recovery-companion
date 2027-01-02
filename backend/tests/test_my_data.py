from datetime import date, timedelta
import pytest
from conftest import auth
from app.auth.dependencies import Identity, current_identity

TODAY = date.today()
TABLES = {"profile", "context", "diagnoses", "medications", "instructions", "recovery_plans", "task_checks", "check_ins"}

def fill(client, headers=None):
    """One of everything the app stores, as the current identity."""
    h = headers if headers is not None else auth()
    client.put("/profiles/me", json={"display_name": "Alex"}, headers=h)
    client.put("/context/me", json={"allergies": "Latex"}, headers=h)
    client.post("/diagnoses", json={"condition_id": "appendectomy_laparoscopic"}, headers={**h, "X-Demo-Role": "clinician"})
    client.post("/medications", json={"name": "Demo med", "dose": "5 mg", "schedule": "Once daily"}, headers=h)
    client.post("/instructions", json={"text": "Walk 20 minutes daily."}, headers=h)
    assert client.post("/plans", json={"condition_id": "appendectomy_laparoscopic", "started_on": (TODAY - timedelta(days=5)).isoformat()}, headers=h).status_code == 201
    assert client.put("/plans/appendectomy_laparoscopic/checks", json={"task_key": "daily:0", "done_on": (TODAY - timedelta(days=1)).isoformat(), "done": True}, headers=h).status_code == 204
    assert client.put(f"/plans/appendectomy_laparoscopic/check-ins/{TODAY.isoformat()}", json={"feeling": 6, "note": "Tired."}, headers=h).status_code == 200

def export(client, headers=None):
    response = client.get("/my-data", headers=headers if headers is not None else auth())
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    return response.json()

def test_export_with_nothing_stored(client):
    body = export(client)
    assert set(body) == {"exported_at", "records"}
    assert body["records"] == {name: [] for name in TABLES}

def test_export_contains_everything_stored(client):
    fill(client)
    records = export(client)["records"]
    assert {name: len(rows) for name, rows in records.items()} == {name: 1 for name in TABLES}
    assert records["profile"][0]["display_name"] == "Alex"
    assert records["diagnoses"][0]["provenance"] == "clinician_entered"
    assert records["check_ins"][0]["plan_id"] == records["recovery_plans"][0]["id"]
    assert records["check_ins"][0]["note"] == "Tired."
    assert all("owner_subject" not in row for rows in records.values() for row in rows)

def test_delete_removes_everything_including_clinician_entries(client):
    fill(client)
    assert client.delete("/my-data", headers=auth()).status_code == 204
    assert export(client)["records"] == {name: [] for name in TABLES}
    assert client.get("/profiles/me", headers=auth()).status_code == 404
    assert client.delete("/my-data", headers=auth()).status_code == 204  # nothing left: still succeeds

def test_clinician_role_cannot_delete_everything(client):
    fill(client)
    assert client.delete("/my-data", headers=auth("clinician")).status_code == 403
    assert len(export(client)["records"]["diagnoses"]) == 1

def test_export_and_delete_touch_only_the_callers_data(setup):
    app, client = setup
    app.dependency_overrides[current_identity] = lambda: Identity(subject="alice")
    fill(client, headers={})
    app.dependency_overrides[current_identity] = lambda: Identity(subject="bob")
    assert export(client, headers={})["records"] == {name: [] for name in TABLES}
    assert client.delete("/my-data").status_code == 204
    app.dependency_overrides[current_identity] = lambda: Identity(subject="alice")
    assert {name: len(rows) for name, rows in export(client, headers={})["records"].items()} == {name: 1 for name in TABLES}
    app.dependency_overrides.clear()

@pytest.mark.parametrize("method", ["GET", "DELETE"])
def test_requires_authentication(client, method):
    assert client.request(method, "/my-data").status_code == 401
