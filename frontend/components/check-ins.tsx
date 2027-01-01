"use client";
import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { Heart, Phone, Siren, Trash2 } from "lucide-react";
import { CONDITIONS, careRequest } from "@/lib/api";

// Mirrors CheckInOutput in backend/app/schemas/plan.py and the condition document's symptoms and get_help.
type Reported = { level: "clinician" | "emergency"; text: string };
type Compared = "better" | "same" | "worse";
type CheckIn = { day: string; feeling: number; compared: Compared | null; symptoms: string[]; warning_signs: Reported[]; note: string | null };
type Doc = { sections: { symptoms: { symptom: string }[]; get_help: Reported[] } };
type PlanSummary = { condition_id: string; started_on: string };
type Sign = Reported & { i: number }; // keeps the index the API expects

const conditions: Record<string, string> = CONDITIONS;
const COMPARED: Record<Compared, string> = { better: "Better", same: "About the same", worse: "Worse" };
const failed = "We couldn’t reach your check-ins. Check that the local API is running, then try again.";
const iso = (d: Date) => d.toLocaleDateString("en-CA");
const dayLabel = (day: string) => new Date(`${day}T12:00:00`).toLocaleDateString(undefined, { weekday: "short", day: "numeric", month: "short" });
const message = (e: unknown) => e instanceof Error ? e.message : failed;
const toggle = (set: Set<number>, i: number) => { const next = new Set(set); if (next.has(i)) next.delete(i); else next.add(i); return next; };

// Repeats the stored advice for warning signs the patient ticked. It never decides whether a sign is present.
function Alerts({ signs }: { signs: Reported[] }) {
  if (!signs.length) return null;
  const emergency = signs.filter(s => s.level === "emergency"), clinician = signs.filter(s => s.level === "clinician");
  return <section className="card guide-section get-help checkin-alert" role="alert">
    {emergency.length > 0 && <><h3 className="emergency"><Siren size={17}/> Seek emergency care now</h3><ul className="guide-list">{emergency.map(s => <li key={s.text}>{s.text}</li>)}</ul></>}
    {clinician.length > 0 && <><h3><Phone size={16}/> Contact your clinician</h3><ul className="guide-list">{clinician.map(s => <li key={s.text}>{s.text}</li>)}</ul></>}
    <p className="field-hint">You ticked {signs.length === 1 ? "this warning sign" : "these warning signs"}. Check-ins aren’t monitored, so nobody else has been told.</p>
  </section>;
}

export function CheckIns() {
  const today = iso(new Date());
  const [plans, setPlans] = useState<PlanSummary[] | null>(null);
  const [selected, setSelected] = useState("");
  const [doc, setDoc] = useState<Doc | null>(null);
  const [history, setHistory] = useState<CheckIn[]>([]);
  const [day, setDay] = useState(today);
  const [feeling, setFeeling] = useState<number | null>(null);
  const [compared, setCompared] = useState<Compared | null>(null);
  const [symptoms, setSymptoms] = useState<Set<number>>(new Set());
  const [signs, setSigns] = useState<Set<number>>(new Set());
  const [note, setNote] = useState("");
  const [error, setError] = useState("");
  const [saved, setSaved] = useState(false);

  useEffect(() => { careRequest<PlanSummary[]>("plans", "patient")
    .then(p => { setPlans(p ?? []); setSelected(p?.[0]?.condition_id ?? ""); }).catch(() => { setPlans([]); setError(failed); }); }, []);

  useEffect(() => { if (!selected) return; setDoc(null); setError("");
    Promise.all([careRequest<Doc>(`conditions/${selected}`, "patient"), careRequest<CheckIn[]>(`plans/${selected}/check-ins`, "patient")])
      .then(([d, h]) => { setDoc(d); setHistory(h ?? []); }).catch(e => setError(message(e)));
  }, [selected]);

  // Fill the form from that day's check-in, matching stored text back to the current lists.
  useEffect(() => { if (!doc) return;
    const existing = history.find(c => c.day === day);
    const pick = (texts: string[] | undefined, list: string[]) => new Set((texts ?? []).map(t => list.indexOf(t)).filter(i => i >= 0));
    setFeeling(existing?.feeling ?? null); setCompared(existing?.compared ?? null); setNote(existing?.note ?? "");
    setSymptoms(pick(existing?.symptoms, doc.sections.symptoms.map(s => s.symptom)));
    setSigns(pick(existing?.warning_signs.map(s => s.text), doc.sections.get_help.map(h => h.text)));
    setSaved(false);
  }, [doc, day, history]);

  async function submit(e: FormEvent) {
    e.preventDefault();
    if (feeling === null) { setError("feeling: Choose a number from 0 to 10."); return; }
    setError(""); setSaved(false);
    try {
      const row = await careRequest<CheckIn>(`plans/${selected}/check-ins/${day}`, "patient", "PUT",
        { feeling, compared, symptoms: [...symptoms], warning_signs: [...signs], note: note.trim() || null });
      if (row) { setHistory(h => [row, ...h.filter(c => c.day !== row.day)].sort((a, b) => b.day.localeCompare(a.day))); setSaved(true); }
    } catch (err) { setError(message(err)); }
  }
  async function remove(target: string) {
    if (!window.confirm(`Delete your check-in for ${dayLabel(target)}?`)) return;
    try { await careRequest(`plans/${selected}/check-ins/${target}`, "patient", "DELETE"); setHistory(h => h.filter(c => c.day !== target)); }
    catch (err) { setError(message(err)); }
  }

  const plan = plans?.find(p => p.condition_id === selected);
  // Emergency signs listed first, in the form and in the alert.
  const help: Sign[] = (doc?.sections.get_help ?? []).map((h, i) => ({ ...h, i })).sort((a, b) => Number(a.level !== "emergency") - Number(b.level !== "emergency"));
  return <div className="guide">
    <div className="role-bar"><p className="field-hint"><strong>A private diary.</strong> Nobody is notified or reviews your check-ins. If you’re worried, contact your clinician; in an emergency, get help straight away.</p></div>
    {plans === null ? <p role="status">Loading your check-ins…</p> : plans.length === 0 ? <p className="empty-note">Check-ins follow a recovery plan. <Link href="/plan">Start a plan</Link> first.</p> :
      <div className="guide-picker" role="group" aria-label="Condition">{plans.map(p => <button key={p.condition_id} type="button" aria-pressed={p.condition_id === selected} onClick={() => setSelected(p.condition_id)}><Heart size={15}/>{conditions[p.condition_id]}</button>)}</div>}
    {error && <div className="error" role="alert">{error}</div>}
    {plan && doc && <>
      <Alerts signs={help.filter(h => signs.has(h.i))}/>
      <form className="card guide-section checkin-form" onSubmit={submit}>
        <div className="checkin-head"><h2>Check-in</h2>
          <label>Day<input type="date" required value={day} min={plan.started_on} max={today} onChange={e => e.target.value && setDay(e.target.value)}/></label></div>
        <fieldset><legend>Have you noticed any of these warning signs?</legend>
          <ul className="checklist">{help.map(h => <li key={h.i}><label><input type="checkbox" checked={signs.has(h.i)} onChange={() => setSigns(s => toggle(s, h.i))}/><span>{h.text}</span></label></li>)}</ul></fieldset>
        <fieldset><legend>How are you feeling overall? <span className="field-hint">0 is the worst, 10 the best. This is for you; it isn’t scored.</span></legend>
          <div className="scale">{Array.from({ length: 11 }, (_, n) => <button key={n} type="button" aria-pressed={feeling === n} aria-label={`${n} out of 10`} onClick={() => setFeeling(n)}>{n}</button>)}</div></fieldset>
        <fieldset><legend>Compared with your last check-in</legend>
          <div className="choices">{(Object.keys(COMPARED) as Compared[]).map(c => <button key={c} type="button" aria-pressed={compared === c} onClick={() => setCompared(compared === c ? null : c)}>{COMPARED[c]}</button>)}</div></fieldset>
        <fieldset><legend>Symptoms you’ve noticed <Link className="field-hint" href="/conditions">Why these happen</Link></legend>
          <ul className="checklist">{doc.sections.symptoms.map((s, i) => <li key={i}><label><input type="checkbox" checked={symptoms.has(i)} onChange={() => setSymptoms(x => toggle(x, i))}/><span>{s.symptom}</span></label></li>)}</ul></fieldset>
        <label className="checkin-note">Notes (optional)<textarea maxLength={500} rows={3} value={note} onChange={e => setNote(e.target.value)}/></label>
        <div className="checkin-actions"><button className="button primary" type="submit">Save check-in</button>{saved && <span role="status" className="field-hint">Saved.</span>}</div>
      </form>
      <section className="card guide-section"><h2>Your history</h2>
        {history.length === 0 ? <p className="empty-note">No check-ins yet.</p> : <ul className="history">{history.map(c => <li key={c.day}>
          <div className="history-head"><strong>{dayLabel(c.day)}</strong><span>Feeling {c.feeling}/10{c.compared && ` · ${COMPARED[c.compared]}`}</span>
            <button type="button" className="text-button" onClick={() => setDay(c.day)}>Edit</button>
            <button type="button" className="text-button" aria-label={`Delete check-in for ${dayLabel(c.day)}`} onClick={() => void remove(c.day)}><Trash2 size={14}/></button></div>
          {c.warning_signs.length > 0 && <ul className="history-signs">{c.warning_signs.map(s => <li key={s.text} className={s.level}>{s.level === "emergency" ? "Emergency sign" : "Contact-your-clinician sign"}: {s.text}</li>)}</ul>}
          {c.symptoms.length > 0 && <p className="why">Noticed: {c.symptoms.join(", ")}</p>}
          {c.note && <p className="why">{c.note}</p>}
        </li>)}</ul>}
        <p className="field-hint">This is what you reported. It isn’t an assessment of how your recovery is going.</p>
      </section>
    </>}
  </div>;
}
