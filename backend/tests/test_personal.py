import pytest
from conftest import auth
from app.content import RULES as SAFETY_RULES, library
from app.content.personal import Patient, warnings

def run(page, conditions=(), medications=(), **context):
    found = warnings(Patient(conditions=frozenset(conditions), medications=tuple(medications), **context), page, library())
    return {w.rule: w for w in found}

def flagged(page, warning):
    return [library()[page].sections.do_avoid[i] for i in warning.flags]

def test_nsaid_with_high_blood_pressure():
    found = run("hypertension", ["hypertension"], ["Ibuprofen"])
    assert "Ibuprofen" in found["nsaid_blood_pressure"].text
    assert run("iron_deficiency_anemia", medications=["Naproxen"], other_conditions="high blood pressure")["nsaid_blood_pressure"]
    # After appendectomy, warn about painkiller choice even before one is recorded, and mark the pain relief item.
    surgery = run("appendectomy_laparoscopic", ["hypertension", "appendectomy_laparoscopic"])["nsaid_blood_pressure"]
    assert [x.action for x in flagged("appendectomy_laparoscopic", surgery)] == ["Take any pain relief at the times your care team advised, especially in the first few days."]
    assert "nsaid_blood_pressure" not in run("hypertension", ["hypertension"])
    assert "nsaid_blood_pressure" not in run("appendectomy_laparoscopic", medications=["Ibuprofen"])

def test_opioid_constipation():
    assert "Co-codamol" in run("appendectomy_laparoscopic", medications=["Co-codamol", "Paracetamol"])["opioid_constipation"].text
    assert run("hypertension", medications=["dihydrocodeine"])["opioid_constipation"]
    assert "opioid_constipation" not in run("appendectomy_laparoscopic", medications=["Tramadol"])  # no supporting source cited yet

def test_iron_with_antacids():
    found = run("iron_deficiency_anemia", ["iron_deficiency_anemia"], ["Gaviscon"])["iron_antacids"]
    assert ["antacid" in x.action for x in flagged("iron_deficiency_anemia", found)] == [True]
    assert run("hypertension", medications=["Ferrous sulfate", "Rennie"])["iron_antacids"]
    assert "iron_antacids" not in run("iron_deficiency_anemia", medications=["Gaviscon"])

def test_potassium_with_kidney_condition():
    found = run("hypertension", ["hypertension"], other_conditions="Chronic kidney disease")["potassium_kidney"]
    assert found.flags and all("potassium" in x.why for x in flagged("hypertension", found))
    assert "potassium_kidney" not in run("iron_deficiency_anemia", other_conditions="CKD stage 3")  # page has no potassium advice
    assert "potassium_kidney" not in run("hypertension", ["hypertension"])

def test_pregnancy():
    assert run("type_2_diabetes", pregnant=True)["pregnancy"]
    assert "pregnancy" not in run("type_2_diabetes", pregnant=False)

def test_other_recorded_conditions():
    assert "Type 2 diabetes" in run("hypertension", ["hypertension", "type_2_diabetes"])["other_conditions"].text
    assert "other_conditions" not in run("hypertension", ["hypertension"])

def test_allergies():
    assert "penicillin" in run("pneumonia_community_home", allergies="penicillin")["allergies"].text
    for nothing in ["  ", "None known", "nkda", "No known drug allergies."]:
        assert "allergies" not in run("pneumonia_community_home", allergies=nothing)

def test_rule_text_passes_content_safety_checks_and_never_changes_content():
    before = {k: d.model_dump() for k, d in library().items()}
    for page in library():
        for warning in run(page, ["hypertension", "iron_deficiency_anemia"], ["Ibuprofen", "Codeine", "Gaviscon"],
                           other_conditions="kidney disease", allergies="nuts", pregnant=True).values():
            assert [label for label, rule in SAFETY_RULES if rule.search(warning.text)] == [], warning.text
    assert {k: d.model_dump() for k, d in library().items()} == before

def test_personal_endpoint(client):
    clinician, patient = auth("clinician"), auth("patient")
    assert client.post("/diagnoses", json={"condition_id": "hypertension"}, headers=clinician).status_code == 201
    assert client.post("/medications", json={"name": "Ibuprofen", "dose": "as on box", "schedule": "when needed"}, headers=patient).status_code == 201
    client.post("/instructions", json={"text": "Check blood pressure at home.", "condition_id": "hypertension"}, headers=patient)
    client.post("/instructions", json={"text": "Bring all your medicines to each visit."}, headers=clinician)
    client.post("/instructions", json={"text": "Diabetes-only note.", "condition_id": "type_2_diabetes"}, headers=clinician)

    body = client.get("/conditions/hypertension/personal", headers=auth()).json()
    assert body["recorded"] is True
    assert [i["text"] for i in body["instructions"]] == ["Bring all your medicines to each visit.", "Check blood pressure at home."]
    assert [w["rule"] for w in body["warnings"]] == ["nsaid_blood_pressure"]
    assert body["warnings"][0]["sources"][0]["url"].startswith("https://www.nhs.uk/")

    other = client.get("/conditions/pneumonia_community_home/personal", headers=auth()).json()
    assert other["recorded"] is False and [i["text"] for i in other["instructions"]] == ["Bring all your medicines to each visit."]
    assert {w["rule"] for w in other["warnings"]} == {"nsaid_blood_pressure", "other_conditions"}
    assert client.get("/conditions/influenza/personal", headers=auth()).status_code == 404

@pytest.mark.parametrize("path", ["/conditions/hypertension/personal"])
def test_personal_requires_authentication(client, path):
    assert client.get(path).status_code == 401
