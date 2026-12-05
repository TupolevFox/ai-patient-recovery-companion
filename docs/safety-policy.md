# Safety and privacy policy — development foundation

This milestone accepts fictional display names only. It provides no diagnosis, prescription, medication guidance, recovery assessment, or symptom triage. Planned features are visibly labeled and cannot be activated. No medical thresholds have been invented.

## Existing safeguards

- Persistent synthetic-data notices and user acknowledgement in the profile form.
- No free-form symptom input or medical upload interface.
- Server-owned profile identity, owner-filtered queries, strict input schema, no-store responses.
- Random server-only development token; never emitted as NEXT_PUBLIC configuration.
- API auth disabled unless explicitly enabled; production startup refused.
- Loopback launch commands; host validation and same-origin mutation checks in the local proxy.
- Database errors do not expose connection strings or SQL in API responses.

## Limits

The development token is a single-user adapter, not patient authentication. Anyone with access to the local frontend can access the same fictional profile. The browser host check is defense in depth, not a substitute for real access control. Developer-facing OpenAPI is available locally.

Local database storage is not application-encrypted; rely on machine protections for synthetic data. There is no patient retention/deletion workflow, clinical audit trail, rate limiting, consent management, multi-user login, or compliance claim. Production is intentionally unsupported.

## Gates before real-patient use

Choose jurisdiction and qualified clinical reviewers; define privacy, consent, retention, deletion, and audit requirements. Implement verified identity and patient authorization, encrypted transport and storage, upload security, least-privilege database credentials, monitoring, and operational recovery.

All clinical generation must use reviewed source fields, approved references, structured outputs, provenance, and safety validation. Unknown or conflicting information must remain unresolved until clarified. Clinician instructions take precedence. Emergency escalation rules and localization require qualified clinical review before a symptom/chat interface is enabled.
