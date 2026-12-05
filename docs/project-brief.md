# AI PATIENT RECOVERY COMPANION
# Complete Project Context & Development Brief for OpenAI Codex

**Document purpose:** Master project explanation and implementation handoff  
**Project name:** AI Patient Recovery Companion  
**Project type:** AI-powered healthcare education and patient recovery support platform  
**Document audience:** OpenAI Codex, AI software engineering agents, full-stack developers, AI engineers, and technical product teams  
**Project stage:** Product concept defined; detailed implementation and technology decisions to be finalized  
**Primary objective:** Build a functional AI companion that helps patients understand their medical condition, prescribed medications, treatment instructions, and recovery process.

---

# PART 1 — UNDERSTANDING THE PROJECT

## 1.1 What are we building?

We are building an AI-powered healthcare companion designed to support patients after medical consultations, hospital treatment, surgery, or diagnosis of a medical condition.

The application should help patients understand the medical information they receive from healthcare professionals.

Patients commonly receive:
- Prescriptions.
- Medical investigation reports.
- Blood test reports.
- Discharge summaries.
- Surgery-related instructions.
- Medication schedules.
- Follow-up instructions.
- Lifestyle recommendations.
- Recovery restrictions.

However, receiving this information does not necessarily mean understanding it.

A patient may leave a hospital knowing the names of their medicines but not understanding:
- Why those medicines were prescribed.
- What each medicine does.
- How each medicine works.
- How long it may take to notice an effect.
- Which side effects may occur.
- Which symptoms are expected during recovery.
- Which symptoms are concerning.
- What activities should be avoided.
- How to organize their daily routine.
- How to follow multiple prescriptions.
- What to do if recovery does not progress as expected.

Our application addresses this gap.

It acts as a personal AI healthcare education and recovery companion that takes the medical information already available to the patient and converts it into clear, understandable, organized, actionable guidance.

The product should make patients better informed and more confident about following their existing treatment plans.

## 1.2 What problem are we solving?

The main problem is the information gap between medical treatment and patient understanding.

Healthcare professionals may provide accurate instructions, but patients can still struggle to interpret them after leaving the hospital.

This is especially challenging for:

1. Patients recovering after surgery.
2. Patients discharged after hospitalization.
3. Patients managing chronic illnesses.
4. Patients taking multiple medicines.
5. Patients who do not understand medical terminology.
6. Patients who have difficulty remembering discharge instructions.
7. Patients who are unsure about normal recovery experiences.
8. Patients who need help organizing their daily treatment routine.

The application should reduce confusion by explaining information in a patient-friendly format.

It should not attempt to replace the medical professional who created the treatment plan.

## 1.3 The central product idea

The central idea is:

**Upload your medical information, understand your treatment, and receive structured support throughout your recovery.**

The application should connect three important stages:

1. Understanding the medical condition and treatment.
2. Understanding what the patient needs to do.
3. Supporting the patient while following the recovery plan.

The application must not be limited to a generic chatbot.

It should be a structured healthcare support platform with patient records, document processing, medication explanations, recovery guidance, and ongoing patient interaction.

---

# PART 2 — WHO WILL USE THE APPLICATION?

The product must support four major patient categories.

## 2.1 General hospital discharge patients

These are patients who have completed hospital treatment and are returning home.

They may receive:
- A discharge summary.
- Prescriptions.
- Investigation reports.
- Instructions about medicines.
- Follow-up appointment information.
- Dietary instructions.
- Activity restrictions.

The application should explain the discharge summary and organize the instructions into an understandable recovery guide.

### Expected experience

The patient uploads their discharge summary and prescription.

The AI explains:
- Why the patient was hospitalized, based on documented information.
- What condition was treated.
- What treatment was provided, if documented.
- Why the listed medicines may have been prescribed.
- What each medicine does.
- What the patient should do after discharge.
- Which instructions need particular attention.
- What the patient should ask their doctor if something is unclear.

The patient should be able to return to the information whenever needed.

## 2.2 Post-surgery patients

These patients require support after surgical procedures.

Their recovery may involve:
- Prescribed medication.
- Wound-care instructions.
- Activity restrictions.
- Rest requirements.
- Dietary instructions.
- Follow-up appointments.
- Physical recovery.
- Monitoring for complications.

The application should organize the surgeon's discharge instructions and explain them in simple language.

It should help patients understand:
- What procedure is documented.
- Why the procedure was performed, where records explain this.
- What the post-operative instructions mean.
- Why prescribed medications may be needed.
- Which activities are restricted.
- What recovery experiences may be expected.
- Which warning signs require professional attention.

The application must never invent procedure-specific restrictions or assume that all patients recovering from the same operation have identical requirements.

## 2.3 Patients with chronic conditions

This category includes patients managing conditions such as:
- Diabetes.
- Hypertension.
- Other chronic conditions.

These patients may need long-term support with:
- Medication understanding.
- Treatment education.
- Daily routines.
- Lifestyle instructions.
- Follow-up requirements.
- Monitoring information.

The application should explain the patient's documented treatment plan and help organize the information.

For example, a patient with diabetes should be able to understand the purpose of their prescribed medicines and the instructions documented by their healthcare professional.

The AI should not independently decide medication changes or create an individualized treatment target without appropriate clinical authorization.

## 2.4 Patients with multiple conditions and complex medication schedules

Some patients have multiple medical conditions and receive several prescriptions.

Their treatment information may include:
- Multiple medicines.
- Different administration times.
- Different treatment durations.
- Different precautions.
- Overlapping lifestyle instructions.
- Multiple follow-up requirements.

The application should help organize this information into a coherent view.

It should identify missing or potentially conflicting instructions and recommend clarification from the treating healthcare professional.

It must not independently resolve uncertain prescription conflicts.

---

# PART 3 — THE MAIN PRODUCT EXPERIENCE

## 3.1 The overall user journey

The primary application flow should be:

```text
PATIENT OPENS APPLICATION
          |
          v
      ONBOARDING
          |
          v
   PATIENT PROFILE
          |
          v
  UPLOAD MEDICAL RECORDS
          |
          v
 DOCUMENT PROCESSING
          |
          v
 INFORMATION EXTRACTION
          |
          v
 PATIENT REVIEWS INFORMATION
          |
          v
   AI EXPLAINS TREATMENT
          |
          v
 AI EXPLAINS MEDICATIONS
          |
          v
  AI EXPLAINS RECOVERY PLAN
          |
          v
 PATIENT REVIEWS GUIDANCE
          |
          v
 RECOVERY CHECK-INS
          |
          v
 RECOVERY HISTORY AND SUPPORT
```

Safety checks should apply throughout the workflow, not only at the end.

## 3.2 Step 1: Onboarding

The patient should enter the application and establish a profile.

The exact onboarding fields are not finalized.

The profile should contain only the information necessary for the supported functionality.

The application should not collect unnecessary sensitive information.

The onboarding experience should explain:
- What the application does.
- What it does not do.
- Why medical documents are requested.
- How the AI will use the submitted information.
- That the application does not replace professional medical care.

## 3.3 Step 2: Medical document upload

This is one of the most important features.

The patient should be able to upload medical documents.

Initial document categories should include:

1. Prescription.
2. Hospital discharge summary.
3. Medical investigation report.
4. Surgery or procedure-related instructions.
5. Other relevant medical documents.

PDF and image support are proposed starting formats, subject to confirmation.

The system should:
- Validate the uploaded file.
- Store the file securely.
- Identify its document type where possible.
- Extract text.
- Detect unreadable or incomplete content.
- Structure the extracted information.
- Present extracted information to the patient for review.

A document must not be considered completely reliable merely because OCR returned text.

## 3.4 Step 3: Medical information extraction

The extraction layer should identify relevant information from uploaded documents.

Examples:

### From a prescription

- Medication name.
- Strength.
- Dosage.
- Frequency.
- Duration.
- Administration instructions.
- Prescriber information, if available.
- Relevant precautions, if documented.

### From a discharge summary

- Documented diagnosis.
- Hospitalization context.
- Procedure or treatment information.
- Discharge date, if available.
- Prescribed medicines.
- Activity instructions.
- Dietary instructions.
- Follow-up instructions.
- Warning signs documented by the treating team.

### From investigation reports

- Test name.
- Reported value.
- Unit.
- Reference range, if present.
- Report date.
- Abnormality flags, if explicitly present.

The extraction system should preserve the original values and their source.

It must not create missing values or infer that an unreported finding is normal.

## 3.5 Step 4: Patient review and confirmation

Before important extracted information is used for personalized explanations, the patient should be able to review it.

The interface should make it possible to:
- View the extracted information.
- Correct an incorrect medication name.
- Correct an incorrect dosage.
- Confirm an instruction.
- Identify missing information.
- Return to the source document.

Each extracted field should have a review state.

Suggested states:

```text
UNREVIEWED
    |
    +----> CONFIRMED
    |
    +----> CORRECTED
    |
    +----> REJECTED
```

The AI should know whether information is:
- Directly extracted.
- Patient-confirmed.
- Patient-corrected.
- AI-generated.
- Retrieved from a clinical reference.

These categories must not be mixed.

---

# PART 4 — THE AI COMPANION: CORE INTELLIGENCE

The AI explanation system is the central intelligence layer of the application.

It should provide structured explanations based on the patient's reviewed medical information and reliable clinical knowledge.

The AI must not simply generate unrestricted medical advice from a short prompt.

It should operate within a controlled workflow.

## 4.1 Understanding the patient's condition

The AI should explain documented medical conditions in simple language.

For each condition, the explanation should cover, where supported:

1. What the condition means.
2. What happens in the body.
3. Why the condition may require treatment.
4. What the patient's records indicate.
5. What the prescribed treatment is intended to address.
6. What aspects of the condition the patient should understand.
7. What questions the patient may wish to ask their doctor.

The AI should distinguish:
- A diagnosis explicitly written by a clinician.
- A finding mentioned in a report.
- A general explanation of a condition.
- An uncertain interpretation.

It must never turn an isolated report finding into a definitive diagnosis.

## 4.2 Understanding what happened medically

Patients often want to know:

"What exactly happened to me?"

The AI should provide a patient-friendly explanation of the documented medical journey.

For example:

- Why the patient was hospitalized, if documented.
- What problem was identified.
- What treatment was provided.
- What the discharge instructions are intended to accomplish.
- What the patient should understand about the next stage of care.

If the medical record does not provide enough information, the AI should clearly state that it cannot determine the missing details.

It should not fabricate a medical history.

## 4.3 Medication explanation engine

This is a major product feature.

For each documented medication, the application should generate a structured explanation.

### Required medication explanation structure

**A. Medication identity**

- Medication name as documented.
- Strength, if documented.
- Dosage, if documented.
- Frequency, if documented.
- Duration, if documented.

**B. Why it may have been prescribed**

Explain the general purpose of the medication and how that purpose relates to the patient's documented treatment plan, when the connection is supported.

**C. How it works**

Explain the medication's general mechanism in simple language.

Avoid unnecessary pharmacological terminology.

**D. When effects may be noticed**

Explain the relevant expected timeframe only when reliable medication-specific information is available.

Distinguish between:
- When the medicine starts acting.
- When the patient may notice symptom improvement.
- When the intended treatment outcome may become apparent.

Do not promise an exact recovery date.

**E. Possible side effects**

Explain relevant common side effects and important precautions using reliable references.

Do not imply that every patient will experience them.

**F. Important precautions**

Explain relevant instructions, interactions, or restrictions when supported by reliable information and the patient's documented plan.

**G. Patient action**

Clearly state that the patient should follow the prescribed instructions and consult the treating professional before changing the medicine.

### Medication example

Use fictional medication data for demonstrations.

The application should never invent a real patient's dosage or medication schedule.

A medication explanation should look conceptually like:

```text
MEDICATION: Example Medication

Why it may have been prescribed:
A plain-language explanation of its general purpose.

How it works:
An understandable description of its action.

When you may notice an effect:
A medically supported timeframe, if available.

Possible side effects:
Relevant known side effects and precautions.

Important instructions:
The documented prescription instructions.

When to ask your doctor:
Situations involving uncertainty, unusual reactions,
or possible conflicts with other medication instructions.
```

## 4.4 Multiple medication understanding

The application should provide a consolidated medication view.

The purpose is to help patients understand their prescriptions as a complete schedule.

It should display:
- Medication names.
- Documented dosage.
- Documented frequency.
- Documented duration.
- Relevant administration instructions.
- Explanation links.

If instructions appear contradictory or incomplete, the system should flag them.

It must not independently decide which instruction is correct.

## 4.5 Treatment explanation engine

The AI should explain the purpose of the documented treatment plan.

Patients should be able to understand:
- Why the treatment may have been prescribed.
- What it is intended to address.
- What the treatment involves.
- What the patient is expected to do.
- What should be clarified with the treating professional.

Treatment explanations must be grounded in documented information.

## 4.6 Recovery education engine

The application should help patients understand their recovery instructions.

It should explain:
- What recovery instructions mean.
- Why a restriction may be important.
- Which self-care activities are documented.
- Which lifestyle instructions are documented.
- What recovery variation may be expected.
- Which symptoms require professional attention.

The application should not assume that every patient with the same diagnosis or surgery needs the same recovery plan.

The individual clinician's instructions take precedence over generic educational information.

## 4.7 Understanding flexibility in recovery routines

An important part of the original concept is helping patients understand how strictly they need to follow a routine.

The AI should distinguish:

1. Instructions that must be followed as prescribed.
2. Instructions that allow flexibility, if the treating team has indicated that flexibility.
3. General suggestions that are not formal medical instructions.
4. Areas where the patient should ask their doctor before making changes.

For example, it should not tell a patient that they can skip a prescribed medicine or ignore a post-operative restriction because a general lifestyle recommendation is flexible.

---

# PART 5 — RECOVERY MANAGEMENT

## 5.1 Recovery dashboard

The patient should have a central dashboard that organizes the important information.

Suggested dashboard sections:

- Patient recovery overview.
- Documented conditions.
- Medication information.
- Recovery plan.
- Important instructions.
- Precautions.
- Follow-up information.
- Recent check-ins.

The dashboard should prioritize useful information rather than displaying an overwhelming amount of medical text.

## 5.2 Recovery plan

The application should transform documented discharge and treatment instructions into an organized recovery plan.

A plan may contain:
- Medication-related tasks.
- Self-care instructions.
- Activity restrictions.
- Follow-up instructions.
- Other clinician-provided recovery activities.

Every actionable instruction should retain its source or be clearly identified as general educational guidance.

The system should not automatically invent schedules that were not provided.

## 5.3 Recovery check-ins

The application should support ongoing patient-reported recovery information.

A check-in may eventually capture:
- How the patient feels.
- Symptoms reported by the patient.
- Changes since the previous check-in.
- Whether documented tasks were completed.
- Other clinically reviewed measurements.

The exact check-in fields, frequency, and condition-specific thresholds are not finalized.

Codex must not invent universal medical thresholds.

## 5.4 Recovery history

The system should preserve patient-reported check-in history.

This allows patients to review what they previously reported.

The application may later display trends, but should not claim that an improving trend proves clinical recovery.

## 5.5 Safety alerts

Safety must be built into the product.

The application should identify potentially concerning reports using clinically reviewed safety rules.

When a serious symptom is reported:
- The system should not delay urgent care.
- It should not continue a lengthy educational conversation before giving escalation guidance.
- It should communicate the appropriate next action.
- It should avoid giving an unsupported diagnosis.

The exact symptom rules and urgency classifications require qualified clinical review.

---

# PART 6 — APPLICATION SCREENS AND INTERFACE REQUIREMENTS

The following screen inventory is proposed from the product concept.

## 6.1 Welcome screen

Purpose:
- Introduce the product.
- Explain its role.
- Communicate the healthcare safety boundary.
- Start onboarding.

## 6.2 Onboarding screen

Purpose:
- Establish the patient profile.
- Explain information usage.
- Collect only required information.

## 6.3 Main dashboard

Purpose:
- Provide a central view of the patient's recovery information.

Suggested cards:
- My condition.
- My medications.
- My recovery plan.
- My documents.
- My latest check-in.

## 6.4 Document upload screen

Purpose:
- Allow patients to submit medical documents.

Requirements:
- Supported format information.
- Upload progress.
- File validation.
- Processing status.
- Clear error messages.

## 6.5 Document review screen

Purpose:
- Show extracted medical information.

Requirements:
- Show the original document or a source reference.
- Show extracted values.
- Allow correction.
- Allow confirmation.
- Highlight uncertain fields.

## 6.6 Condition explanation screen

Purpose:
- Explain the patient's documented condition.

The interface should organize information into readable sections rather than one very long AI-generated response.

## 6.7 Medication guide screen

Purpose:
- Explain each medication.

Each medication should have a separate, structured explanation.

## 6.8 Medication schedule screen

Purpose:
- Display the documented prescription schedule in an understandable format.

Do not generate a schedule from incomplete or ambiguous dosage information.

## 6.9 Recovery plan screen

Purpose:
- Display organized treatment and recovery instructions.

Each instruction should indicate whether it came from:
- A clinician document.
- Patient-confirmed information.
- General educational guidance.

## 6.10 Daily check-in screen

Purpose:
- Allow the patient to report relevant recovery information.

The check-in must be simple and accessible.

## 6.11 Recovery history screen

Purpose:
- Show historical patient-reported information.

Do not present the information as a definitive medical assessment.

## 6.12 Precautions screen

Purpose:
- Display relevant warnings, restrictions, and safety guidance.

Emergency guidance should be easy to recognize.

---

# PART 7 — SYSTEM ARCHITECTURE

## 7.1 Suggested technology stack

These technologies were previously suggested, not finalized.

| Layer | Suggested technology |
|---|---|
| Frontend | Next.js |
| UI framework | React |
| Frontend language | TypeScript |
| Backend | Python |
| API framework | FastAPI |
| Database | PostgreSQL |
| Optional vector search | pgvector |
| Document extraction | OCR service |
| AI | Configurable language-model provider |
| Workflow management | Modular backend orchestration |

Do not assume credentials or provider accounts exist.

Do not hard-code an unconfirmed AI or OCR provider.

## 7.2 High-level architecture

```text
                 PATIENT
                    |
                    v
          NEXT.JS WEB APPLICATION
                    |
                    v
              FASTAPI BACKEND
                    |
       +------------+------------+
       |            |            |
       v            v            v
   AUTH SERVICE  PATIENT      DOCUMENT
                 SERVICE      SERVICE
                    |            |
                    v            v
               POSTGRESQL      OCR
                    |            |
                    +------+-----+
                           |
                           v
                 STRUCTURED MEDICAL DATA
                           |
                           v
                    AI ORCHESTRATOR
                           |
           +---------------+---------------+
           |               |               |
           v               v               v
      CONDITION       MEDICATION       RECOVERY
     EXPLANATION      EXPLANATION      EXPLANATION
           |               |               |
           +---------------+---------------+
                           |
                           v
                   KNOWLEDGE SERVICE
                           |
                           v
                    SAFETY REVIEW
                           |
                           v
                PATIENT-FACING OUTPUT
                           |
                           v
                 RECOVERY MANAGEMENT
```

## 7.3 Backend responsibilities

The backend should manage:

- Patient profiles.
- Authentication and authorization.
- Document uploads.
- File metadata.
- OCR processing.
- Extracted medical information.
- Patient corrections.
- Medication records.
- Condition records.
- AI explanation requests.
- Recovery plans.
- Check-in history.
- Safety events.

## 7.4 AI orchestration

AI generation should be controlled through backend workflows.

The frontend should not directly control clinical prompts or expose AI provider credentials.

A suggested workflow:

```text
INPUT
  |
  v
LOAD PATIENT-CONTEXT
  |
  v
LOAD REVIEWED MEDICAL DATA
  |
  v
RETRIEVE RELEVANT CLINICAL SOURCES
  |
  v
BUILD STRUCTURED AI REQUEST
  |
  v
GENERATE EXPLANATION
  |
  v
VALIDATE OUTPUT
  |
  v
SAFETY CHECK
  |
  v
SAVE OUTPUT AND SOURCE REFERENCES
  |
  v
RETURN TO FRONTEND
```

The workflow should fail safely if essential information is missing.

## 7.5 Suggested AI responsibilities

These are logical responsibilities, not a requirement to deploy multiple independent agents.

| Component | Responsibility |
|---|---|
| Document extraction component | Extract information from medical documents |
| Patient context component | Assemble relevant reviewed patient information |
| Condition explanation component | Explain documented conditions |
| Medication explanation component | Explain prescribed medications |
| Recovery explanation component | Explain treatment and recovery instructions |
| Safety component | Check for unsupported claims and escalation needs |
| Orchestrator | Coordinate the workflow and manage output |

A single model with separate controlled workflows may be sufficient for the first MVP.

Do not introduce multi-agent complexity without a demonstrated need.

---

# PART 8 — DATABASE AND DATA MANAGEMENT

The following is a preliminary data model. It must be validated before implementation.

## 8.1 Main entities

### User

- id
- email
- authentication_reference
- created_at
- updated_at

### PatientProfile

- id
- user_id
- profile_information
- created_at
- updated_at

### MedicalDocument

- id
- patient_id
- document_type
- file_reference
- processing_status
- uploaded_at
- processed_at

### ExtractedMedicalData

- id
- document_id
- data_type
- extracted_content
- confidence
- source_location
- review_status
- reviewed_at

### MedicalCondition

- id
- patient_id
- condition_name
- source_reference
- status
- created_at

### Medication

- id
- patient_id
- medication_name
- strength
- dosage
- frequency
- duration
- administration_instructions
- source_reference
- review_status

### TreatmentInstruction

- id
- patient_id
- instruction_type
- instruction_text
- source_reference
- review_status

### MedicationExplanation

- id
- medication_id
- explanation
- evidence_reference
- generated_at
- model_reference

### RecoveryPlan

- id
- patient_id
- plan_status
- created_at
- updated_at

### RecoveryTask

- id
- recovery_plan_id
- task_type
- description
- schedule
- source_reference
- status

### RecoveryCheckIn

- id
- patient_id
- reported_information
- created_at

### SafetyEvent

- id
- patient_id
- event_type
- severity
- action_guidance
- created_at

### KnowledgeSource

- id
- source_name
- source_reference
- version
- reviewed_at

### AIInteraction

- id
- patient_id
- interaction_type
- input_reference
- output_reference
- source_references
- created_at

## 8.2 Data provenance

Every important medical fact should retain information about where it came from.

Possible source types:

- Uploaded medical document.
- Patient-entered information.
- Patient-confirmed extracted information.
- Approved clinical knowledge source.
- AI-generated explanation.

Do not store AI-generated interpretations as though they were clinician-confirmed diagnoses.

## 8.3 Suggested processing states

Document:

```text
UPLOADED
PROCESSING
EXTRACTED
NEEDS_REVIEW
REVIEWED
FAILED
```

Extracted information:

```text
UNREVIEWED
CONFIRMED
CORRECTED
REJECTED
```

Recovery plan:

```text
DRAFT
ACTIVE
COMPLETED
ARCHIVED
```

Recovery task:

```text
PENDING
COMPLETED
SKIPPED
CANCELLED
```

---

# PART 9 — SAFETY, PRIVACY, AND TRUST

This is a healthcare-related application. Safety and privacy must be architectural requirements, not cosmetic additions.

## 9.1 Medical boundaries

The application is an educational and recovery-support companion.

It must not:
- Diagnose independently.
- Prescribe medicines.
- Change dosages.
- Recommend stopping prescribed medicines.
- Override a treating clinician's instructions.
- Claim that a patient is fully recovered.
- Provide false certainty about medical outcomes.

## 9.2 Uncertainty handling

The AI must explicitly identify:
- Missing information.
- Unreadable information.
- Conflicting records.
- Unconfirmed patient information.
- Unsupported interpretations.

It should say when it does not have enough information.

It should not fill gaps with plausible-sounding assumptions.

## 9.3 Source grounding

Medical explanations should be grounded in reliable clinical sources.

Where possible, important explanations should include:
- Source name.
- Source reference.
- Relevant supporting information.
- Review or version information.

The approved clinical source list is still an open decision.

## 9.4 Patient privacy

The system should:
- Protect patient documents.
- Restrict access by patient identity and authorization.
- Secure data in transit and at rest.
- Avoid unnecessary data collection.
- Maintain appropriate access records.
- Define retention and deletion policies.

The initial launch jurisdiction and its exact legal requirements must be confirmed before real-patient deployment.

## 9.5 Emergency escalation

The system should have a clinically reviewed process for potentially serious symptoms.

If a patient reports an emergency:
- Prioritize immediate appropriate care guidance.
- Do not ask unnecessary follow-up questions before giving urgent guidance.
- Do not provide a speculative diagnosis.
- Do not encourage the patient to rely on the chatbot instead of emergency services.

The exact rules must be approved by qualified clinical reviewers.

---

# PART 10 — IMPLEMENTATION ROADMAP

Codex should build the application in small, testable stages.

## Phase 1: Repository and application foundation

Tasks:

1. Create frontend project.
2. Create backend project.
3. Configure TypeScript.
4. Configure FastAPI.
5. Set up PostgreSQL.
6. Create environment configuration.
7. Establish basic application routing.
8. Create initial patient profile model.
9. Add database migrations.
10. Add basic tests.

Deliverable:

A running application with a basic patient profile and backend connectivity.

## Phase 2: Document upload

Tasks:

1. Create upload interface.
2. Implement backend upload endpoint.
3. Validate supported files.
4. Store documents securely.
5. Save document metadata.
6. Add processing statuses.
7. Add clear failure handling.
8. Test supported and unsupported documents.

Deliverable:

A patient can upload a medical document and see its processing status.

## Phase 3: OCR and information extraction

Tasks:

1. Select and configure an OCR provider.
2. Extract text.
3. Classify document types.
4. Extract structured fields.
5. Store extraction results.
6. Track source references.
7. Add confidence and review states.
8. Build the document review screen.
9. Allow patient correction.

Deliverable:

A patient can view, correct, and confirm extracted medical information.

## Phase 4: AI explanation engine

Tasks:

1. Create a configurable AI service.
2. Define structured input schemas.
3. Implement patient-context assembly.
4. Implement condition explanations.
5. Implement medication explanations.
6. Implement treatment explanations.
7. Implement source retrieval.
8. Add output validation.
9. Add safety checks.
10. Store generated explanations.

Deliverable:

A patient can receive understandable explanations grounded in reviewed information.

## Phase 5: Recovery management

Tasks:

1. Create recovery plan model.
2. Organize documented instructions.
3. Create recovery task model.
4. Display recovery guidance.
5. Implement check-in submission.
6. Store patient-reported history.
7. Display previous check-ins.

Deliverable:

A patient can review their recovery plan and submit recovery information.

## Phase 6: Safety and quality

Tasks:

1. Define safety scenarios.
2. Implement escalation workflow.
3. Test incomplete prescriptions.
4. Test conflicting instructions.
5. Test concerning symptom reports.
6. Test hallucination-resistant prompts and output validation.
7. Conduct clinical review.
8. Perform authorization and privacy tests.

Deliverable:

A tested MVP with documented safety limitations.

## Phase 7: Deployment

Tasks:

1. Select hosting provider.
2. Configure production environment.
3. Configure secure database.
4. Configure document storage.
5. Configure secrets.
6. Configure monitoring.
7. Perform security checks.
8. Deploy controlled MVP.

Deliverable:

A controlled, deployable application ready for an appropriately reviewed pilot.

---

# PART 11 — MVP ACCEPTANCE CRITERIA

The first MVP should demonstrate one complete patient journey.

A successful demonstration should show:

1. A patient can access the application.
2. A patient can establish a profile.
3. A patient can upload a medical document.
4. The system can process or clearly reject the document.
5. Extracted information is displayed.
6. The patient can correct extracted information.
7. The system can explain a documented condition.
8. The system can explain a documented medication.
9. The system can explain discharge instructions.
10. The system can organize basic recovery guidance.
11. Important explanations retain source references.
12. Missing information is identified.
13. Conflicting information is flagged.
14. The AI does not invent medical details.
15. The AI does not prescribe or change medication.
16. Patient information is protected by access controls.
17. Safety-sensitive inputs receive appropriate escalation behavior.

The MVP should be tested with synthetic or appropriately de-identified sample records before real-patient use.

---

# PART 12 — IMPORTANT IMPLEMENTATION RULES FOR CODEX

The following instructions apply throughout development.

## Rule 1: Understand before implementing

Before creating or modifying major application components, inspect the existing repository.

If a repository already exists:
- Preserve useful existing code.
- Understand the existing architecture.
- Identify dependencies.
- Avoid replacing working components without justification.

Do not assume that the repository is empty.

## Rule 2: Do not invent product requirements

If an implementation detail is not defined in this document:
- Check the existing codebase.
- Check the project documentation.
- Identify the ambiguity.
- Ask for clarification when the choice materially affects architecture or safety.

Do not silently turn an optional feature into an MVP requirement.

## Rule 3: Keep the implementation modular

Separate:
- UI components.
- Backend API.
- Database models.
- Document extraction.
- AI provider integration.
- Knowledge retrieval.
- Safety logic.
- Recovery management.

Do not put the entire application into one large component or one oversized backend file.

## Rule 4: Keep external providers replaceable

AI and OCR integrations should use clean service interfaces.

Provider credentials must be stored in environment variables or a secure secret manager.

Never expose private credentials in frontend code.

## Rule 5: Use structured AI outputs

Do not rely entirely on free-form text.

Where appropriate, request structured outputs for:
- Extracted medications.
- Conditions.
- Treatment instructions.
- Recovery tasks.
- Explanations.
- Safety findings.

Validate generated data before saving or displaying it.

## Rule 6: Preserve medical data provenance

Never lose the connection between a displayed medical fact and its source.

Make it possible to identify whether information came from:
- A medical document.
- Patient input.
- A reviewed correction.
- An approved clinical source.
- AI-generated explanation.

## Rule 7: Treat uncertainty as a first-class state

Do not assume that every uploaded document is complete.

Do not assume that every extracted value is correct.

Do not assume that every patient has the same recovery needs.

Do not assume that a medication's general purpose is necessarily the reason it was prescribed to a particular patient.

## Rule 8: Safety before convenience

If an AI-generated response is potentially unsafe, do not display it merely because the model returned a response.

Apply validation and escalation rules.

## Rule 9: Build incrementally

Complete one working milestone at a time.

After each milestone:
- Run tests.
- Check the user flow.
- Check API behavior.
- Check database changes.
- Check error handling.
- Update documentation.

Do not attempt to implement the entire platform in one unverified generation step.

## Rule 10: Document implementation decisions

Maintain:
- README.md
- architecture.md
- api-specification.md
- data-model.md
- safety-policy.md
- setup instructions
- environment variable documentation

If a technical decision is made that was not in the original project specification, document why it was selected.

---

# PART 13 — OPEN DECISIONS THAT MUST NOT BE ASSUMED

The following decisions remain unconfirmed.

| Decision | Current status |
|---|---|
| Final product name | Working name only |
| Web versus mobile application | Not finalized |
| AI model provider | Not selected |
| OCR provider | Not selected |
| Clinical knowledge providers | Not selected |
| Hosting provider | Not selected |
| Authentication provider | Not selected |
| Supported document formats | Not finalized |
| Launch country | India was considered in planning, but launch scope is unconfirmed |
| Supported languages | Not finalized |
| Caregiver access | Not finalized |
| Clinician dashboard | Not finalized |
| Medication reminder functionality | Not finalized |
| Recovery check-in fields | Not finalized |
| Recovery monitoring frequency | Not finalized |
| Clinical escalation thresholds | Require clinical review |
| Data retention policy | Not finalized |
| Pricing or business model | Not discussed |
| External hospital integrations | Not discussed |

Codex should use configurable interfaces and clearly documented placeholders where appropriate rather than inventing these decisions.

---

# PART 14 — FIRST TASK FOR CODEX

Before starting full development, perform the following first task.

## Task: Repository inspection and implementation planning

1. Inspect the entire existing project repository.
2. Identify the current framework, languages, dependencies, and architecture.
3. Identify what is already implemented.
4. Identify missing functionality relative to this document.
5. Check whether frontend and backend are already connected.
6. Check whether database configuration exists.
7. Identify existing AI or OCR integrations.
8. Identify security and authentication gaps.
9. Propose a minimal implementation plan based on the actual repository.
10. Present the findings and recommended first milestone.

Do not immediately rewrite the project.

If the repository is empty, prepare the proposed frontend/backend foundation.

If the repository already contains an application, extend it while preserving existing working functionality.

## Expected first response from Codex

Before implementing major changes, Codex should provide:

- Current repository overview.
- Existing technology stack.
- Existing modules and features.
- Missing modules.
- Architecture gaps.
- Security concerns.
- Dependencies and credentials required.
- Recommended implementation order.
- Files it intends to create or modify for the first milestone.

After the plan is clear, begin implementation of the first approved milestone.

---

# FINAL PRODUCT VISION

The AI Patient Recovery Companion should become a reliable digital companion that helps patients understand their medical treatment and navigate their recovery journey.

It should transform complicated medical documents and instructions into clear explanations and organized recovery guidance.

Its value does not come from pretending to replace a doctor.

Its value comes from helping patients understand what their healthcare professionals have already recommended, why those recommendations matter, what they need to do, and when they should seek additional professional help.

**The product should make healthcare information easier to understand, treatment instructions easier to follow, and recovery support easier to access.**

**Primary product principle: Explain. Organize. Support. Escalate when necessary. Never replace clinical judgment.**