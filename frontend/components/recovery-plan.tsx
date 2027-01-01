"use client";
import Link from "next/link";
import { FormEvent, useEffect, useState } from "react";
import { ClipboardList, Phone, Siren, Stethoscope, Trash2 } from "lucide-react";
import { CONDITIONS, Entry, careRequest } from "@/lib/api";

// Mirrors backend/app/schemas/plan.py.
type Task = { key: string; kind: "daily" | "once"; text: string; detail: string | null; category: string | null; source: "library" | "care_team"; provenance: string | null };
type Check = { task_key: string; done_on: string };
type Plan = {
  condition_id: string; title: string; framing: "recovery" | "management"; review_status: string; started_on: string; current_stage: number;
  stages: { stage: string; range: string; factors: string }[]; tasks: Task[]; checks: Check[]; get_help: { level: "clinician" | "emergency"; text: string }[];
};

const conditions: Record<string, string> = CONDITIONS;
const CATEGORY: Record<string, string> = { diet: "Diet", activity: "Activity", habit: "Habit", medication_timing: "Medicine timing" };
const failed = "We couldn’t reach your plan. Check that the local API is running, then try again.";
// Local calendar dates as YYYY-MM-DD; noon avoids daylight-saving edge cases.
const iso = (d: Date) => d.toLocaleDateString("en-CA");
const shift = (day: string, n: number) => { const d = new Date(`${day}T12:00:00`); d.setDate(d.getDate() + n); return iso(d); };
const between = (a: string, b: string) => Math.round((new Date(`${b}T12:00:00`).getTime() - new Date(`${a}T12:00:00`).getTime()) / 86_400_000);
const dayLabel = (day: string) => new Date(`${day}T12:00:00`).toLocaleDateString(undefined, { weekday: "short", day: "numeric" });
const message = (e: unknown) => e instanceof Error ? e.message : failed;

function StartPlan({ diagnosis, onStart }: { diagnosis: Entry; onStart: (startedOn: string) => Promise<void> }) {
  const today = iso(new Date());
  const [startedOn, setStartedOn] = useState(diagnosis.diagnosed_on ?? today);
  const submit = (e: FormEvent) => { e.preventDefault(); void onStart(startedOn); };
  return <section className="card guide-section"><h2>Start a plan for {conditions[diagnosis.condition_id ?? ""]}</h2>
    <p className="field-hint">The plan turns the general guidance for this condition into stages, a daily checklist, and checkpoints. You choose which stage you’re at; the companion doesn’t assess your recovery.</p>
    <form className="care-form" onSubmit={submit}>
      <label htmlFor="plan-start">Start date<input id="plan-start" type="date" required value={startedOn} max={today} onChange={e => setStartedOn(e.target.value)}/></label>
      <button className="button primary" type="submit">Start plan</button>
    </form>
  </section>;
}

function PlanView({ plan, flags, onUpdate, onToggle, onDelete }: {
  plan: Plan; flags: Set<number>;
  onUpdate: (change: { started_on?: string; current_stage?: number }) => void;
  onToggle: (key: string, done: boolean, on: string) => void;
  onDelete: () => void;
}) {
  const today = iso(new Date());
  const [day, setDay] = useState(today);
  const daily = plan.tasks.filter(t => t.kind === "daily");
  const once = plan.tasks.filter(t => t.kind === "once");
  const done = (key: string, on: string) => plan.checks.some(c => c.task_key === key && c.done_on === on);
  const week = Array.from({ length: 7 }, (_, i) => shift(today, i - 6));
  const managed = plan.framing === "management";
  const help = (level: "emergency" | "clinician") => plan.get_help.filter(h => h.level === level);
  return <>
    <section className="card guide-section plan-header">
      <div><h2>{plan.title}</h2><p className="field-hint">Day {between(plan.started_on, today) + 1} since you started. The general guidance here isn’t yet reviewed by a clinician; your care team’s advice comes first. <Link href="/check-ins">Check in today</Link></p></div>
      <label className="plan-start">Started on<input type="date" value={plan.started_on} max={today} onChange={e => e.target.value && onUpdate({ started_on: e.target.value })}/></label>
    </section>

    <section className="card guide-section"><h2>{managed ? "Your routine" : "Where are you in your recovery?"}</h2>
      <p className="field-hint">You choose your stage. Time ranges are typical, not targets; ask your clinician if you’re not sure where you are.</p>
      <ol className="stages">{plan.stages.map((s, i) => <li key={i} className={i === plan.current_stage ? "current" : i < plan.current_stage ? "past" : ""}>
        <div><strong>{s.stage}</strong> <span className="status-chip complete">{s.range}</span><span className="why">{s.factors}</span></div>
        <button type="button" className="button secondary" aria-pressed={i === plan.current_stage} onClick={() => onUpdate({ current_stage: i })}>{i === plan.current_stage ? "You’re here" : "I’m here"}</button>
      </li>)}</ol>
    </section>

    <section className="card guide-section"><h2>Day by day</h2>
      <div className="week" role="group" aria-label="Choose a day">{week.map(d => {
        const count = daily.filter(t => done(t.key, d)).length;
        return <button key={d} type="button" aria-pressed={d === day} disabled={d < plan.started_on} onClick={() => setDay(d)}>
          <span>{d === today ? "Today" : dayLabel(d)}</span><small>{d < plan.started_on ? "–" : `${count}/${daily.length}`}</small></button>;
      })}</div>
      <ul className="checklist">{daily.map(t => { const index = Number(t.key.split(":")[1]); return <li key={t.key}>
        <label><input type="checkbox" checked={done(t.key, day)} onChange={e => onToggle(t.key, e.target.checked, day)}/>
          <span><strong>{t.text}</strong> <span className="status-chip">{CATEGORY[t.category ?? ""]}</span>{flags.has(index) && <Link className="check-chip" href="/conditions">Check with your clinician</Link>}<span className="why">{t.detail}</span></span></label>
      </li>; })}</ul>
    </section>

    <section className="card guide-section"><h2>Checkpoints</h2>
      <ul className="checklist">{once.map(t => { const check = plan.checks.find(c => c.task_key === t.key); return <li key={t.key}>
        <label><input type="checkbox" checked={!!check} onChange={() => onToggle(t.key, !check, check?.done_on ?? today)}/>
          <span>{t.source === "care_team" && <Stethoscope size={14} className="inline-icon" aria-label="From your care team"/>}{t.text}
            {t.source === "care_team" && <span className={`status-chip ${t.provenance === "clinician_entered" ? "complete" : ""}`}>{t.provenance === "clinician_entered" ? "Entered by clinician" : "Entered by patient"}</span>}
            {check && <span className="why">Done {check.done_on}</span>}</span></label>
      </li>; })}</ul>
    </section>

    <section className="card guide-section get-help"><h2>When to get help</h2>
      <h3 className="emergency"><Siren size={17}/> Seek emergency care now</h3><ul className="guide-list">{help("emergency").map((x, i) => <li key={i}>{x.text}</li>)}</ul>
      <h3><Phone size={16}/> Contact your clinician</h3><ul className="guide-list">{help("clinician").map((x, i) => <li key={i}>{x.text}</li>)}</ul>
      <p className="field-hint">Sources and explanations are on <Link href="/conditions">Understand my condition</Link>.</p>
    </section>

    <button type="button" className="text-button plan-delete" onClick={onDelete}><Trash2 size={14}/> Stop tracking this plan</button>
  </>;
}

export function RecoveryPlan() {
  const [diagnoses, setDiagnoses] = useState<Entry[] | null>(null);
  const [planned, setPlanned] = useState<string[]>([]);
  const [selected, setSelected] = useState("");
  const [plan, setPlan] = useState<Plan | null | undefined>(undefined); // undefined while loading, null when not started
  const [flags, setFlags] = useState<Set<number>>(new Set());
  const [error, setError] = useState("");

  useEffect(() => { void (async () => {
    try {
      const [d, p] = await Promise.all([careRequest<Entry[]>("diagnoses", "patient"), careRequest<{ condition_id: string }[]>("plans", "patient")]);
      const ids = (p ?? []).map(x => x.condition_id);
      setDiagnoses(d ?? []); setPlanned(ids);
      setSelected((d ?? []).find(x => ids.includes(x.condition_id ?? ""))?.condition_id ?? d?.[0]?.condition_id ?? "");
    } catch { setDiagnoses([]); setError(failed); }
  })(); }, []);

  useEffect(() => { if (!selected) return; setPlan(undefined); setError("");
    // careRequest returns null for a GET 404, which here means no plan yet.
    Promise.all([careRequest<Plan>(`plans/${selected}`, "patient"), careRequest<{ warnings: { flags: number[] }[] }>(`conditions/${selected}/personal`, "patient")])
      .then(([p, personal]) => { setPlan(p); setFlags(new Set(personal?.warnings.flatMap(w => w.flags))); })
      .catch(e => { setPlan(null); setError(message(e)); });
  }, [selected]);

  async function save(path: string, method: string, body?: object) {
    setError("");
    try { return await careRequest<Plan>(path, "patient", method, body); } catch (e) { setError(message(e)); throw e; }
  }
  const start = async (startedOn: string) => {
    const created = await save("plans", "POST", { condition_id: selected, started_on: startedOn, current_stage: 0 }).catch(() => null);
    if (created) { setPlan(created); setPlanned(ids => [...ids, selected]); }
  };
  const update = (change: { started_on?: string; current_stage?: number }) => { if (!plan) return;
    void save(`plans/${selected}`, "PUT", { started_on: plan.started_on, current_stage: plan.current_stage, ...change }).then(p => p && setPlan(p)).catch(() => {}); };
  const toggle = (key: string, done: boolean, on: string) => { if (!plan) return;
    const before = plan;
    setPlan({ ...plan, checks: done ? [...plan.checks, { task_key: key, done_on: on }] : plan.checks.filter(c => !(c.task_key === key && c.done_on === on)) });
    void save(`plans/${selected}/checks`, "PUT", { task_key: key, done_on: on, done }).catch(() => setPlan(before));
  };
  const remove = () => { if (!window.confirm("Stop tracking this plan? Its ticks will be deleted.")) return;
    void save(`plans/${selected}`, "DELETE").then(() => { setPlan(null); setPlanned(ids => ids.filter(id => id !== selected)); }).catch(() => {}); };

  const diagnosis = diagnoses?.find(d => d.condition_id === selected);
  return <div className="guide">
    <div className="role-bar"><p className="field-hint">Plans follow diagnoses your care team has already made. Record a diagnosis in <Link href="/care">Care details</Link> to plan for it.</p></div>
    {diagnoses === null ? <p role="status">Loading your plans…</p> : diagnoses.length === 0 ? <p className="empty-note">No diagnoses recorded yet.</p> :
      <div className="guide-picker" role="group" aria-label="Condition">{diagnoses.map(d => <button key={d.id} type="button" aria-pressed={d.condition_id === selected} onClick={() => setSelected(d.condition_id ?? "")}>
        <ClipboardList size={15}/>{conditions[d.condition_id ?? ""]}{planned.includes(d.condition_id ?? "") && <span className="status-chip complete">Plan started</span>}</button>)}</div>}
    {error && <div className="error" role="alert">{error}</div>}
    {selected && plan === undefined && !error && <p role="status">Loading…</p>}
    {plan === null && diagnosis && <StartPlan key={selected} diagnosis={diagnosis} onStart={start}/>}
    {plan && <PlanView key={plan.condition_id} plan={plan} flags={flags} onUpdate={update} onToggle={toggle} onDelete={remove}/>}
  </div>;
}
