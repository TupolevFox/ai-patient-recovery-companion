import os
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from pydantic import ValidationError
from app.auth.dependencies import Identity, current_identity
from app.config import Settings
from app.main import create_app

TOKEN = "test-token-that-is-long-enough-for-local-use"

@pytest.fixture
def setup(tmp_path, monkeypatch):
    url = os.environ.get("TEST_DATABASE_URL", f"sqlite:///{tmp_path}/test.db")
    monkeypatch.setenv("DATABASE_URL", url)
    command.upgrade(Config("alembic.ini"), "head")
    app = create_app(Settings(database_url=url, dev_auth_enabled=True, dev_api_token=TOKEN))
    with TestClient(app) as client:
        yield app, client
    command.downgrade(Config("alembic.ini"), "base")

@pytest.fixture
def client(setup):
    return setup[1]

def auth():
    return {"Authorization": f"Bearer {TOKEN}"}

def test_profile_persists_across_application_restart(setup):
    app, client = setup
    assert client.get("/profiles/me", headers=auth()).status_code == 404
    created = client.put("/profiles/me", headers=auth(), json={"display_name": " Alex Demo "})
    assert created.status_code == 200
    assert created.json()["display_name"] == "Alex Demo"
    assert created.json()["provenance"] == "patient_entered"
    assert "owner_subject" not in created.json()
    with TestClient(create_app(app.state.settings)) as second:
        loaded = second.get("/profiles/me", headers=auth()).json()
        assert loaded["id"] == created.json()["id"]
        updated = second.put("/profiles/me", headers=auth(), json={"display_name": "Sam Demo"})
        assert updated.json()["id"] == created.json()["id"]
        assert updated.json()["display_name"] == "Sam Demo"

@pytest.mark.parametrize("data", [{"display_name": " "}, {"display_name": "x" * 81}, {}, {"display_name": "Alex", "owner_subject": "victim"}, {"display_name": "Alex", "diagnosis": "invented"}])
def test_reject_invalid_and_unknown_fields(client, data):
    assert client.put("/profiles/me", headers=auth(), json=data).status_code == 422

@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer wrong"}, {"Authorization": f"Basic {TOKEN}"}])
def test_requires_valid_authentication(client, headers):
    assert client.get("/profiles/me", headers=headers).status_code == 401
    assert client.put("/profiles/me", headers=headers, json={"display_name": "Alex"}).status_code == 401

def test_identity_isolation(setup):
    app, client = setup
    app.dependency_overrides[current_identity] = lambda: Identity(subject="alice")
    a = client.put("/profiles/me", json={"display_name": "Alice Demo"}).json()
    app.dependency_overrides[current_identity] = lambda: Identity(subject="bob")
    assert client.get("/profiles/me").status_code == 404
    b = client.put("/profiles/me", json={"display_name": "Bob Demo"}).json()
    assert a["id"] != b["id"]
    app.dependency_overrides[current_identity] = lambda: Identity(subject="alice")
    assert client.get("/profiles/me").json()["display_name"] == "Alice Demo"
    assert client.get(f"/profiles/{b['id']}").status_code == 404
    app.dependency_overrides.clear()

def test_client_cannot_choose_identity(client):
    client.put("/profiles/me", headers=auth(), json={"display_name": "Demo"})
    result = client.get("/profiles/me?owner_subject=other", headers={**auth(), "X-Patient-ID": "other"})
    assert result.json()["display_name"] == "Demo"

def test_health_readiness_and_headers(client):
    assert client.get("/health").json()["mode"] == "synthetic-only"
    assert client.get("/ready").status_code == 200
    assert client.get("/profiles/me", headers=auth()).headers["cache-control"] == "no-store"
    assert client.get("/health", headers={"Host": "evil.example"}).status_code == 400

def test_missing_migration_is_not_ready(tmp_path):
    app = create_app(Settings(database_url=f"sqlite:///{tmp_path}/empty.db", dev_auth_enabled=True, dev_api_token=TOKEN))
    with TestClient(app) as client:
        assert client.get("/ready").status_code == 503
        response = client.get("/profiles/me", headers=auth())
        assert response.status_code == 503
        assert "SELECT" not in response.text

def test_authentication_disabled_by_default(tmp_path):
    app = create_app(Settings(database_url=f"sqlite:///{tmp_path}/empty.db", dev_auth_enabled=False))
    with TestClient(app) as client:
        assert client.get("/profiles/me", headers=auth()).status_code == 503

@pytest.mark.parametrize("settings", [{"app_env": "production"}, {"app_env": "production", "dev_auth_enabled": True, "dev_api_token": TOKEN}, {"dev_auth_enabled": True, "dev_api_token": "short"}])
def test_fail_closed_configuration(settings):
    with pytest.raises(ValidationError):
        Settings(**settings)
