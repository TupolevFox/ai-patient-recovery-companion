# Safety and privacy policy

## Scope

The companion explains a diagnosis that a clinician or patient has already been given. It never diagnoses, never prescribes, and never changes a treatment. Diagnoses, medications, and clinician instructions are always user inputs.

Within that boundary it will explain:

- what is happening in the body, including expected bodily and chemical changes;
- symptoms that may arise and why they happen;
- what to do, eat, and avoid, and how each practice affects the body and condition;
- the expected recovery timeline (or, for chronic conditions, the management routine);
- what supports an ideal recovery;
- red flags that need medical attention.

This content is general education for the condition, adjusted only by fixed, testable rules for the patient's recorded context. It is not individual medical advice.

## Current state (milestones 1–5, and check-ins and privacy controls from milestone 6)

The implemented app stores a fictional display name and user-entered care details: diagnoses from the five supported conditions, medications as prescribed, clinician instructions, and optional patient context. It also shows general, stored explanations for the five conditions, drafted from MedlinePlus and NHS pages and marked as not yet reviewed by a clinician. A fixed set of tested rules adds notes based on what the user recorded (for example ibuprofen with high blood pressure), each deferring to the clinician or pharmacist, and shows the user's clinician instructions first. A recovery plan turns the stored guidance into a checklist; the patient chooses their own stage, the app computes nothing from the typical time ranges, and the plan always shows when to get help. Check-ins are a private diary: the patient rates how they feel on their own 0–10 scale and ticks listed symptoms and warning signs. Ticking a warning sign immediately repeats that sign's stored advice (emergency first), and the app states that nobody is notified. The patient can download everything stored for them as a JSON file or delete all of it; deletion is permanent and includes clinician-entered records. Answers are never scored, compared to thresholds, or used to say how recovery is going. It never tells anyone to start, stop, or change a medicine, and gives no recovery assessment or symptom triage. Planned features are visibly labeled and cannot be activated. No medical thresholds have been invented.

## Content rules (milestones 2–5)

1. **No diagnosis or prescription.** The app never suggests a condition, medication, dose, or schedule. It never tells a patient to start, stop, skip, or change a medication or dose.
2. **Clinician instructions win.** Clinician-entered instructions are shown above generated content. Where generated content may differ, the app says to follow the clinician.
3. **Every claim is sourced.** Condition content comes only from the approved sources in `docs/content-library.md`. A claim without a citation is rejected.
4. **Red flags are always shown.** Every condition page includes a "When to get help" section, regardless of how recovery is going.
5. **No reassurance triage.** Symptom explanations describe why a symptom happens. They never say a specific patient's symptom is normal or safe to ignore.
6. **Conflicts are surfaced, not resolved silently.** When a patient's other conditions or medications conflict with general advice (for example NSAID pain relief with hypertension, or iron with antacids), the app shows a warning and defers to the clinician. Conflict rules are fixed code with tests, not AI judgement.
7. **Chronic conditions are not "cured".** Type 2 diabetes and hypertension get a management routine, not a recovery countdown.
8. **Review status is visible.** Each condition page shows whether its content is unreviewed or clinician-reviewed, with its sources and generation date.

The first version covers five conditions only: iron-deficiency anemia, type 2 diabetes, hypertension, community-acquired pneumonia (treated at home), and laparoscopic appendectomy recovery. Conditions with highly individual advice or triage-heavy phases (cancer, heart failure, chronic kidney disease, dengue, mental health, pregnancy, paediatrics) are out of scope until clinical design covers them.

## Data minimisation

Only fields a feature needs are collected. Milestone 2 adds: diagnoses (from the five), medications as prescribed, clinician instructions, and optional age range, sex, pregnancy status, other conditions (free text), and allergies. Every entry records whether a clinician or the patient entered it. Data remains synthetic.

## Existing safeguards

- Persistent synthetic-data notices and user acknowledgement in the profile form.
- No free-form symptom input or medical upload interface.
- Server-owned profile identity, owner-filtered queries, strict input schema, no-store responses.
- Random server-only development token; never emitted as NEXT_PUBLIC configuration.
- API auth disabled unless explicitly enabled; production startup refused.
- Loopback launch commands; host validation and same-origin mutation checks in the local proxy.
- Database errors do not expose connection strings or SQL in API responses.
- No AI provider is called at runtime. Condition content is generated offline and stored (see `docs/content-library.md`).
- Stored condition content must pass the schema and safety checks, or the backend refuses to start. It is labelled unreviewed until a clinician signs it off, and every page links to "When to get help".

## Limits

The development token is a single-user adapter, not patient authentication. Anyone with access to the local frontend can access the same fictional profile. The clinician/patient role switch is a demo control, not access control: anyone using the local frontend can pick either role. The browser host check is defense in depth, not a substitute for real access control. Developer-facing OpenAPI is available locally.

Local database storage is not application-encrypted; rely on machine protections for synthetic data. Patients can download or delete all their data. By decision, data is kept until the patient deletes it, with no automatic expiry, and deleting includes clinician-entered records. There is no clinical audit trail, rate limiting, consent management, multi-user login, or compliance claim. Production is intentionally unsupported. See `docs/security-review.md` (2 January 2027) for what was checked, what was fixed, and the risks accepted for the local demo.

## Gates before real-patient use

Choose jurisdiction and qualified clinical reviewers; define privacy, consent, retention, deletion, and audit requirements. Implement verified identity with clinician and patient roles, patient authorization, encrypted transport and storage, upload security, least-privilege database credentials, monitoring, and operational recovery.

All condition content must be clinician-reviewed. Unknown or conflicting information must remain unresolved until clarified. Emergency escalation rules and localization require qualified clinical review before a symptom/chat interface or live AI generation is enabled.
