"use client";
import { FormEvent, useEffect, useState } from "react";
import { LoaderCircle, Plus, Stethoscope, Trash2, UserRound } from "lucide-react";
import { CONDITIONS, Entry, Role, careRequest } from "@/lib/api";

type Field = { key: string; label: string; type?: "text" | "date" | "textarea" | "select"; options?: Record<string, string>; required?: boolean; max?: number };
type Section = { path: string; title: string; hint: string; fields: Field[]; summary: (entry: Entry) => (string | null | false)[] };

const conditions: Record<string, string> = CONDITIONS;
const since = (date: string | null) => date && `since ${date}`;

const SECTIONS: Section[] = [
  { path: "diagnoses", title: "Diagnoses", hint: "Conditions a clinician has already diagnosed. The companion never diagnoses.",
    fields: [{ key: "condition_id", label: "Condition", type: "select", options: conditions, required: true }, { key: "diagnosed_on", label: "Diagnosed on (optional)", type: "date" }, { key: "severity_or_stage", label: "Severity or stage (optional)", max: 80 }],
    summary: e => [conditions[e.condition_id ?? ""], e.severity_or_stage, since(e.diagnosed_on)] },
  { path: "medications", title: "Medications", hint: "Exactly as prescribed. The companion never suggests medicines or doses.",
    fields: [{ key: "name", label: "Medicine", required: true, max: 120 }, { key: "dose", label: "Dose", required: true, max: 80 }, { key: "schedule", label: "When to take it", required: true, max: 120 }, { key: "started_on", label: "Started on (optional)", type: "date" }],
    summary: e => [e.name, e.dose, e.schedule, since(e.started_on)] },
  { path: "instructions", title: "Clinician instructions", hint: "What the care team said. These always take precedence over general information.",
    fields: [{ key: "text", label: "Instruction", type: "textarea", required: true, max: 1500 }, { key: "condition_id", label: "Related condition (optional)", type: "select", options: conditions }],
    summary: e => [e.text, e.condition_id && conditions[e.condition_id]] },
];

const CONTEXT_FIELDS: Field[] = [
  { key: "age_range", label: "Age range", type: "select", options: { under_18: "Under 18", "18_39": "18–39", "40_64": "40–64", "65_plus": "65 or older" } },
  { key: "sex", label: "Sex", type: "select", options: { female: "Female", male: "Male", intersex: "Intersex", prefer_not_to_say: "Prefer not to say" } },
  { key: "pregnancy", label: "Pregnant", type: "select", options: { no: "No", yes: "Yes", not_applicable: "Not applicable" } },
  { key: "other_conditions", label: "Other conditions (not listed above)", max: 300 },
  { key: "allergies", label: "Allergies", max: 300 },
];

const blank = (fields: Field[]) => Object.fromEntries(fields.map(f => [f.key, ""]));
const toBody = (fields: Field[], values: Record<string, string>) => Object.fromEntries(fields.map(f => [f.key, values[f.key]?.trim() || null]));
const message = (error: unknown) => error instanceof Error ? error.message : "Something went wrong. Please try again.";
const Provenance = ({ entry }: { entry: Entry }) => <span className={`status-chip ${entry.provenance === "clinician_entered" ? "complete" : ""}`}>{entry.provenance === "clinician_entered" ? "Entered by clinician" : "Entered by patient"}</span>;

function Inputs({ id, fields, values, onChange }: { id: string; fields: Field[]; values: Record<string, string>; onChange: (key: string, value: string) => void }) {
  return <>{fields.map(f => {
    const props = { id: `${id}-${f.key}`, value: values[f.key] ?? "", required: f.required, onChange: (e: { target: { value: string } }) => onChange(f.key, e.target.value) };
    return <label key={f.key} htmlFor={props.id} className={f.type === "textarea" ? "wide" : ""}>{f.label}
      {f.type === "select" ? <select {...props}><option value="">{f.required ? "Choose…" : "Not specified"}</option>{Object.entries(f.options ?? {}).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select>
        : f.type === "textarea" ? <textarea {...props} maxLength={f.max} rows={3} />
        : <input {...props} type={f.type ?? "text"} maxLength={f.max} max={f.type === "date" ? new Date().toLocaleDateString("en-CA") : undefined} autoComplete="off" />}
    </label>;
  })}</>;
}

function EntrySection({ section, role }: { section: Section; role: Role }) {
  const [entries, setEntries] = useState<Entry[] | null>(null);
  const [values, setValues] = useState(blank(section.fields));
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  useEffect(() => { careRequest<Entry[]>(section.path, "patient").then(r => setEntries(r ?? [])).catch(e => { setEntries([]); setError(message(e)); }); }, [section.path]);
  async function run(action: () => Promise<void>) { setBusy(true); setError(""); try { await action(); } catch (e) { setError(message(e)); } finally { setBusy(false); } }
  const add = (event: FormEvent) => { event.preventDefault(); void run(async () => {
    const created = await careRequest<Entry>(section.path, role, "POST", toBody(section.fields, values));
    if (created) setEntries(list => [...(list ?? []), created]);
    setValues(blank(section.fields));
  }); };
  const remove = (entry: Entry) => run(async () => { await careRequest(`${section.path}/${entry.id}`, role, "DELETE"); setEntries(list => list?.filter(e => e.id !== entry.id) ?? null); });
  return <section className="card care-card" aria-labelledby={`${section.path}-title`}>
    <h2 id={`${section.path}-title`}>{section.title}</h2>
    <p className="field-hint">{section.hint}</p>
    {entries === null ? <p role="status" className="field-hint">Loading…</p> : entries.length === 0 ? <p className="empty-note">Nothing recorded yet.</p> :
      <ul className="entry-list">{entries.map(entry => { const [main, ...rest] = section.summary(entry); const locked = role === "patient" && entry.provenance === "clinician_entered"; return <li key={entry.id}>
        <div><strong>{main}</strong>{rest.some(Boolean) && <span>{rest.filter(Boolean).join(" · ")}</span>}</div>
        <Provenance entry={entry} />
        <button type="button" className="icon-button" onClick={() => remove(entry)} disabled={busy || locked} aria-label={`Remove ${main}`} title={locked ? "Entered by a clinician. Switch to the clinician view to remove it." : "Remove"}><Trash2 size={16} /></button>
      </li>; })}</ul>}
    <form className="care-form" onSubmit={add}>
      <Inputs id={section.path} fields={section.fields} values={values} onChange={(key, value) => setValues(v => ({ ...v, [key]: value }))} />
      <button className="button secondary" type="submit" disabled={busy}>{busy ? <LoaderCircle size={16} className="spin" /> : <Plus size={16} />} Add</button>
    </form>
    {error && <p role="alert" className="error">{error}</p>}
  </section>;
}

function ContextSection({ role }: { role: Role }) {
  const [saved, setSaved] = useState<Entry | null>(null);
  const [values, setValues] = useState(blank(CONTEXT_FIELDS));
  const [state, setState] = useState<"loading" | "idle" | "saving" | "saved">("loading");
  const [error, setError] = useState("");
  const fill = (entry: Entry) => { setSaved(entry); setValues(Object.fromEntries(CONTEXT_FIELDS.map(f => [f.key, entry[f.key] ?? ""]))); };
  useEffect(() => { careRequest<Entry>("context/me", "patient").then(r => { if (r) fill(r); setState("idle"); }).catch(e => { setState("idle"); setError(message(e)); }); }, []);
  async function save(event: FormEvent) {
    event.preventDefault(); setState("saving"); setError("");
    try { const r = await careRequest<Entry>("context/me", role, "PUT", toBody(CONTEXT_FIELDS, values)); if (r) fill(r); setState("saved"); }
    catch (e) { setError(message(e)); setState("idle"); }
  }
  return <section className="card care-card" aria-labelledby="context-title">
    <div className="care-card-heading"><h2 id="context-title">About you</h2>{saved && <Provenance entry={saved} />}</div>
    <p className="field-hint">Only what helps tailor general information later. All fields are optional.</p>
    <form className="care-form" onSubmit={save}>
      <Inputs id="context" fields={CONTEXT_FIELDS} values={values} onChange={(key, value) => { setState("idle"); setValues(v => ({ ...v, [key]: value })); }} />
      <button className="button secondary" type="submit" disabled={state === "loading" || state === "saving"}>{state === "saving" ? <LoaderCircle size={16} className="spin" /> : null} Save</button>
    </form>
    <p role="status" className="field-hint">{state === "saved" ? "Saved." : ""}</p>
    {error && <p role="alert" className="error">{error}</p>}
  </section>;
}

export function CareDetails() {
  const [role, setRole] = useState<Role>("patient");
  useEffect(() => { if (localStorage.getItem("demo-role") === "clinician") setRole("clinician"); }, []);
  const choose = (next: Role) => { setRole(next); localStorage.setItem("demo-role", next); };
  return <div className="care-page">
    <div className="role-bar">
      <div className="role-switch" role="group" aria-label="Entering details as">
        <button type="button" aria-pressed={role === "patient"} onClick={() => choose("patient")}><UserRound size={16} /> Patient</button>
        <button type="button" aria-pressed={role === "clinician"} onClick={() => choose("clinician")}><Stethoscope size={16} /> Clinician</button>
      </div>
      <p className="field-hint">Demo control. Each entry records who entered it, and a patient can’t change a clinician’s entries. In a real app, your role would come from your sign-in.</p>
    </div>
    <div className="care-grid">
      {SECTIONS.map(section => <EntrySection key={section.path} section={section} role={role} />)}
      <ContextSection role={role} />
    </div>
  </div>;
}
