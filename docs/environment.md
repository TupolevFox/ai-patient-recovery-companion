# Environment variables

Backend reads `backend/.env` when launched from `backend/`. Frontend reads `frontend/.env.local`.

| Variable | Location | Meaning |
|---|---|---|
| APP_ENV | Backend | development or test; production fails closed |
| DATABASE_URL | Backend | SQLAlchemy PostgreSQL URL; local default port 55432 in sample configuration |
| DEV_AUTH_ENABLED | Backend | Defaults false; true enables synthetic identity only |
| DEV_API_TOKEN | Both servers | Matching random secret, minimum 32 characters; never browser-public |
| ALLOWED_HOSTS | Backend, optional | JSON array; defaults localhost, 127.0.0.1, testserver |
| API_BASE_URL | Frontend server | Local API origin, default http://127.0.0.1:8000 |
| POSTGRES_PASSWORD | Compose, optional | Overrides local demonstration password; update DATABASE_URL too |
| TEST_DATABASE_URL | Tests, optional | Disposable PostgreSQL database; tests apply/roll back schema |

`python3 scripts/configure.py` creates matching files only if neither exists. If either exists, it exits without changing files so a partial configuration is not silently overwritten. Set both tokens together when rotating. No credentials are required for AI, OCR, clinical references, or hosting at this stage.

The optional development database launcher uses fixed fictional local credentials and binds loopback. It is for this local synthetic project only.

Use `python3 scripts/configure.py --sqlite` for a fresh synthetic preview when PostgreSQL cannot run. The SQLite URL is `sqlite:///./demo.db`; records persist in the backend directory. Existing files are still left untouched.
