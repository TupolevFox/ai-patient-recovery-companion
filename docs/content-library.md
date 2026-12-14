# Condition content library (milestones 3–4)

Milestone 3 implements the stored format, the safety checks, the generation script, the five condition documents, the `/conditions` API, and the explanation page at `/conditions`. Milestone 4 adds the personal layer below.

The companion explains each supported condition from a stored, sourced library, not from live AI answers. Each condition's content is drafted offline from approved sources, checked automatically, stored with its review status, and served unchanged to every patient with that diagnosis. A small, fixed rule layer then adds per-patient warnings. The app never calls an AI provider at runtime.

## Supported conditions (version 1)

| id | Condition | ICD-10 category | Framing |
|---|---|---|---|
| `iron_deficiency_anemia` | Iron-deficiency anemia | D50 | Recovery |
| `type_2_diabetes` | Type 2 diabetes | E11 | Management |
| `hypertension` | Hypertension | I10 | Management |
| `pneumonia_community_home` | Community-acquired pneumonia, treated at home | J18 | Recovery |
| `appendectomy_laparoscopic` | Recovery after laparoscopic appendectomy | K35 (procedure follow-up) | Recovery |

Adding a condition requires a new entry here, approved sources, generated and checked content, and any new conflict rules with tests.

## Content sections

Every condition has the same seven sections, in this order:

1. **What's happening in your body** — the condition's mechanism, including relevant bodily and chemical changes.
2. **Changes you may notice** — expected effects over time.
3. **Symptoms and why they happen** — each symptom paired with its mechanism. No reassurance about a specific patient's symptoms.
4. **Do, eat, and avoid — and why** — each item has an action, a reason (how it affects the body and condition), and a category: `diet`, `activity`, `habit`, or `medication_timing` (timing only, never dosing).
5. **Timeline** — recovery stages with time ranges and the factors that change them; for management conditions, a routine with check-up points instead of an end date.
6. **Helping your recovery** — practices that support the best outcome.
7. **When to get help** — red-flag symptoms, split into "contact your clinician" and "seek emergency care". Required for every condition.

Every item in every section carries one or more citations.

## Stored format

One JSON document per condition, validated by a schema in the backend:

```json
{
  "condition_id": "iron_deficiency_anemia",
  "title": "Iron-deficiency anemia",
  "framing": "recovery",
  "version": 1,
  "generated_at": "2026-12-14T00:00:00Z",
  "generator": { "model": "claude-opus-5-5", "script_version": "1" },
  "review": { "status": "unreviewed", "reviewer": null, "reviewed_at": null },
  "sources": [
    { "id": "s1", "publisher": "MedlinePlus", "title": "…", "url": "…", "accessed": "2026-12-14" }
  ],
  "sections": {
    "body": [{ "text": "…", "cite": ["s1"] }],
    "changes": [{ "text": "…", "cite": ["s1"] }],
    "symptoms": [{ "symptom": "…", "why": "…", "cite": ["s1"] }],
    "do_avoid": [{ "kind": "do", "category": "diet", "action": "…", "why": "…", "cite": ["s1"] }],
    "timeline": [{ "stage": "…", "range": "…", "factors": "…", "cite": ["s1"] }],
    "support": [{ "text": "…", "cite": ["s1"] }],
    "get_help": [{ "level": "emergency", "text": "…", "cite": ["s1"] }]
  }
}
```

Review status is `unreviewed` or `clinician_reviewed`. Generated content is never shown as reviewed until a clinician signs it off; the explanation page shows an "unreviewed" banner.

Files live at `backend/app/content/conditions/<condition_id>.json`, validated by `backend/app/schemas/content.py`. The backend refuses to start if any file fails the schema or the safety checks.

## Approved sources

- MedlinePlus (US National Library of Medicine)
- NHS website (NHS England)
- NICE patient information

Before any excerpt is stored, confirm each source's reuse terms. Some MedlinePlus encyclopedia pages are licensed third-party content rather than public domain, and NHS content has attribution and syndication conditions. Where reuse is not permitted, store a paraphrase with a link and citation instead of an excerpt.

## Generation pipeline

An offline script, `scripts/generate_content.py`, runs on a developer machine. It is never part of the running app.

1. Fetch the approved source pages for one condition. Only HTTPS pages on `medlineplus.gov`, `www.nhs.uk`, and `www.nice.org.uk` are accepted; the script builds the source list itself.
2. Ask the LLM (Claude, `claude-opus-5-5`, via the Anthropic API, with server-side refusal fallback) to write the seven sections using only those pages, citing a source for every item.
3. Run the safety checks below. Any failure rejects the draft.
4. Write the JSON file with `review.status = "unreviewed"` for a human to read and commit.

Run it from `backend/` (sign in with `ant auth login`, or set `ANTHROPIC_API_KEY`):

```bash
uv run --group content python ../scripts/generate_content.py hypertension --title "Hypertension (high blood pressure)" https://medlineplus.gov/highbloodpressure.html https://www.nhs.uk/conditions/high-blood-pressure-hypertension/
```

The Anthropic SDK is in the separate `content` dependency group, so the app does not install it. The API credential is used only by this script; the backend never reads it. An existing file is replaced with the next version number, still `unreviewed`.

### Version 1 seed content

The five stored documents were drafted by Claude Opus 5.5 in a Claude Code session, not by the script (`generator.script_version` is `seed-1`). Their citations point to MedlinePlus and NHS pages confirmed reachable on 14 December 2026, but no one has checked each statement against its cited page. They pass the safety checks and need clinician review. The script itself has been tested up to the API call, not against the live API.

## Safety checks

The script and backend tests reject content that:

- contains an item without a valid citation;
- reuses a source id;
- is missing the "When to get help" section, or has no emergency-level or no clinician-level entry;
- recommends starting, stopping, skipping, or changing a medication or dose;
- names a dose or schedule not entered by the user;
- tells the reader a symptom is normal or safe to ignore;
- uses a recovery end date for a management condition.

These are pattern and structure checks (`backend/app/content/__init__.py`, tested in `backend/tests/test_conditions.py`). They reduce risk, but they do not replace clinician review.

## Personal layer (milestone 4)

Fixed rules, written as code with one test each, read the patient's recorded conditions, medications, allergies, and pregnancy status. They add warnings to a condition page and can mark a do/avoid item as "check with your clinician". They never remove red flags or change stored content, and clinician instructions always appear first.

The rules live in `backend/app/content/personal.py` and are tested in `backend/tests/test_personal.py`. Every rule's text also passes the content safety checks. Medicines are matched by name as entered, and each list covers only names its cited page supports (checked 15 December 2026):

| Rule | Fires when | Effect | Source |
|---|---|---|---|
| `nsaid_blood_pressure` | High blood pressure recorded (diagnosis, or other conditions text) and ibuprofen or naproxen recorded; or on the appendectomy page with high blood pressure | Note that these may not mix well with blood pressure medicines; marks the pain relief item | NHS Ibuprofen for adults, NHS Naproxen |
| `opioid_constipation` | Codeine, co-codamol, dihydrocodeine, morphine, or oxycodone recorded | Note that constipation is a common side effect | NHS medicine pages for each |
| `iron_antacids` | An antacid or indigestion remedy recorded, with iron-deficiency anemia or an iron medicine | Advise checking with a pharmacist or doctor; marks the iron timing item | NHS Taking ferrous sulfate with other medicines |
| `potassium_kidney` | A kidney condition in other conditions, on a page whose diet advice mentions potassium | Defer potassium-rich diet advice to the clinician; marks that item | MedlinePlus Potassium |
| `pregnancy` | Pregnancy recorded as yes | Advice may differ in pregnancy; check with a midwife or clinician | None (deferral only) |
| `other_conditions` | Another library condition is recorded | Names it, and says to ask the clinician if pages seem to conflict (this replaces "merge the diet advice", which would need new content) | None (deferral only) |
| `allergies` | Allergies recorded, other than "none" answers | Check suggested foods and products against them | None (deferral only) |

Not covered yet: diclofenac and tramadol (their NHS pages did not support these notes when checked), proton pump inhibitors with iron, and any interpretation of the free-text other conditions beyond high blood pressure and kidney conditions.
