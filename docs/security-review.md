# Security review — 2 January 2027

Scope: the FastAPI backend, the Next.js proxy and pages, configuration, the developer scripts, and dependencies, as of milestone 6 (check-ins and privacy controls). The app is a local, single-user, synthetic-data demonstration; this review does not cover deployment, and it does not replace one before real patients use it. Re-review once real sign-in exists.

## Fixed

| Finding | Severity | Fix |
|---|---|---|
| Pages sent no Content-Security-Policy, so injected script could load code or send data anywhere | Medium | CSP on every route: `default-src 'self'`, `connect-src 'self'`, `object-src 'none'`, `base-uri 'self'`, `form-action 'self'`, `frame-ancestors 'none'`; plus a Permissions-Policy denying camera, microphone, location, payment, and USB (`frontend/next.config.ts`) |
| The content generator followed redirects, so a page that redirected off NHS, MedlinePlus, or NICE would have been recorded as coming from the approved address | Low | The final URL after redirects must still be https on an approved host (`scripts/generate_content.py`) |
| The 4 KiB care-proxy body cap rejected valid entries: 1,500 non-Latin characters (the backend's instruction limit) can take over 4,500 bytes | Bug | Cap raised to 8 KiB |

## Checked and in order

- **Secrets:** no credentials in the code or git history; `.env` files are gitignored and created owner-only (0600); the API token is server-side only and compared in constant time.
- **Access to data:** every query is filtered by the caller's identity, including plans, check-ins, personal notes, export, and delete. Tests cover another identity's data staying invisible.
- **Input:** every request body is a strict pydantic schema (unknown fields rejected, lengths, enums, index ranges, dates). Queries use the SQLAlchemy ORM; the only raw SQL is a constant readiness check.
- **Proxy:** only allowlisted paths; writes need a same-origin `Origin` header (CSRF); non-local `Host` headers are refused (DNS rebinding); JSON only; streamed body cap; 5-second timeout; upstream errors become a generic 503. Probed live on 2 January 2027.
- **Network:** the frontend, backend, and development database listen on 127.0.0.1 only, so the host and origin checks can't be bypassed from other machines.
- **Output:** React escapes all text; nothing renders raw HTML; content links must be `https://` and open with `noopener noreferrer`. Responses are `no-store` and `nosniff`; pages can't be framed.
- **Dependencies:** `npm audit` (frontend and dev-tools) and `uv audit` (backend) report no known vulnerabilities.

## Accepted for the local demo (must change before real patients)

- One shared development identity, and a patient/clinician switch that anyone at the local frontend can use. Real sign-in with verified roles is still to do.
- `script-src` allows inline scripts (and `eval` in development), because Next.js bootstrap scripts need a per-request nonce otherwise. Move to a nonce-based CSP before any deployment.
- No rate limiting.
- The backend has no body-size limit of its own; it relies on the proxy, and on being reachable only locally with the token.
- OpenAPI docs are served without sign-in on the local backend.
- The SQLite demo database is created with default permissions (readable by other accounts on the same computer); run `chmod 600 backend/demo.db` on a shared machine. Storage isn't encrypted by the app.
- Validation errors echo the submitted value back to the same caller.
- Check-in history and the data export are returned in one response, without paging.
