"""Generate matching local-only environment files without overwriting existing ones."""
from pathlib import Path
import secrets
import os
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("--sqlite", action="store_true", help="Use persistent SQLite for a synthetic local preview without PostgreSQL.")
args = parser.parse_args()

root = Path(__file__).resolve().parents[1]
backend = root / "backend/.env"
frontend = root / "frontend/.env.local"
if backend.exists() or frontend.exists():
    print("Environment file(s) already exist. Existing configuration was left unchanged.")
    raise SystemExit(0)
token = secrets.token_urlsafe(32)
database = "sqlite:///./demo.db" if args.sqlite else "postgresql+psycopg://companion:companion_local@127.0.0.1:55432/companion"
values = {
    backend: "APP_ENV=development\nDATABASE_URL=" + database + "\nDEV_AUTH_ENABLED=true\nDEV_API_TOKEN=" + token + "\n",
    frontend: "API_BASE_URL=http://127.0.0.1:8000\nDEV_API_TOKEN=" + token + "\n",
}
for path, contents in values.items():
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as file:
        file.write(contents)
print("Created matching local environment files. No secrets printed.")
