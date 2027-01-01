from datetime import date, timedelta
import pytest
from conftest import auth
from app.content import library

TODAY = date.today()
START = TODAY - timedelta(days=5)
DOC = library()["appendectomy_laparoscopic"].sections
URL = "/plans/appendectomy_laparoscopic/check-ins"
EMERGENCY = [i for i, h in enumerate(DOC.get_help) if h.level == "emergency"]
CLINICIAN = [i for i, h in enumerate(DOC.get_help) if h.level == "clinician"]

def save(client, on=TODAY, **body):
    return client.put(f"{URL}/{on.isoformat()}", json={"feeling": 6, **body}, headers=auth())

def start_plan(client):
    return client.post("/plans", json={"condition_id": "appendectomy_laparoscopic", "started_on": START.isoformat()}, headers=auth())

@pytest.fixture
def plan(client):
    client.post("/diagnoses", json={"condition_id": "appendectomy_laparoscopic"}, headers=auth())
    assert start_plan(client).status_code == 201

def test_check_ins_need_a_plan(client):
    assert save(client).status_code == 404
    assert client.get(URL, headers=auth()).status_code == 404

def test_check_in_stores_what_was_reported(client, plan):
    response = save(client, feeling=4, compared="worse", symptoms=[3, 0], warning_signs=[CLINICIAN[0], EMERGENCY[0]], note="Sore today.")
    assert response.status_code == 200
    body = response.json()
    assert body["symptoms"] == [DOC.symptoms[0].symptom, DOC.symptoms[3].symptom]
    # Emergency signs first, so the most urgent advice is never below less urgent advice.
    assert body["warning_signs"] == [{"level": "emergency", "text": DOC.get_help[EMERGENCY[0]].text},
                                     {"level": "clinician", "text": DOC.get_help[CLINICIAN[0]].text}]
    assert (body["feeling"], body["compared"], body["note"], body["provenance"]) == (4, "worse", "Sore today.", "patient_entered")
    # Nothing beyond what was reported: no score, status, or assessment.
    assert set(body) == {"day", "feeling", "compared", "symptoms", "warning_signs", "note", "provenance", "updated_at"}

def test_one_check_in_per_day_and_history_newest_first(client, plan):
    earlier = TODAY - timedelta(days=2)
    save(client, on=earlier, feeling=3)
    save(client, feeling=5)
    save(client, feeling=7, symptoms=[1])  # same day: updates, doesn't add
    history = client.get(URL, headers=auth()).json()
    assert [(c["day"], c["feeling"]) for c in history] == [(TODAY.isoformat(), 7), (earlier.isoformat(), 3)]
    assert history[0]["symptoms"] == [DOC.symptoms[1].symptom] and history[0]["warning_signs"] == []

@pytest.mark.parametrize("on, body", [
    (TODAY, {"feeling": 11}),
    (TODAY, {"feeling": -1}),
    (TODAY, {"feeling": 5.5}),
    (TODAY, {"symptoms": [len(DOC.symptoms)]}),
    (TODAY, {"symptoms": [0, 0]}),
    (TODAY, {"warning_signs": [len(DOC.get_help)]}),
    (TODAY, {"compared": "much better"}),
    (TODAY, {"note": "x" * 501}),
    (TODAY, {"score": 3}),  # unknown field
    (TODAY + timedelta(days=1), {}),  # future
    (START - timedelta(days=1), {}),  # before the plan started
])
def test_invalid_check_ins(client, plan, on, body):
    assert save(client, on=on, **body).status_code == 422

def test_feeling_is_required(client, plan):
    assert client.put(f"{URL}/{TODAY.isoformat()}", json={}, headers=auth()).status_code == 422

def test_deleting_check_ins_and_plans(client, plan):
    save(client)
    day = f"{URL}/{TODAY.isoformat()}"
    assert client.delete(day, headers=auth()).status_code == 204
    assert client.delete(day, headers=auth()).status_code == 404
    save(client)
    assert client.delete("/plans/appendectomy_laparoscopic", headers=auth()).status_code == 204
    start_plan(client)
    assert client.get(URL, headers=auth()).json() == []

@pytest.mark.parametrize("method, path", [("GET", URL), ("PUT", f"{URL}/{TODAY.isoformat()}"), ("DELETE", f"{URL}/{TODAY.isoformat()}")])
def test_check_ins_require_authentication(client, method, path):
    assert client.request(method, path).status_code == 401
