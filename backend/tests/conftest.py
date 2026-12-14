import os
import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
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

def auth(role: str | None = None):
    headers = {"Authorization": f"Bearer {TOKEN}"}
    if role:
        headers["X-Demo-Role"] = role
    return headers
