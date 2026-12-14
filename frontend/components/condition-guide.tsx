"use client";
import { Fragment, useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, BookOpen, HeartHandshake, Phone, Siren, Stethoscope } from "lucide-react";
import { Entry, careRequest } from "@/lib/api";

// Mirrors backend/app/schemas/content.py.
type Cited = { cite: string[] };
type Summary = { condition_id: string; title: string; framing: "recovery" | "management"; review_status: "unreviewed" | "clinician_reviewed" };
type Doc = Omit<Summary, "review_status"> & {
  review: { status: Summary["review_status"] };
  sources: { id: string; publisher: string; title: string; url: string }[];
  sections: {
    body: (Cited & { text: string })[];
    changes: (Cited & { text: string })[];
    symptoms: (Cited & { symptom: string; why: string })[];
    do_avoid: (Cited & { kind: "do" | "avoid"; category: string; action: string; why: string })[];
    timeline: (Cited & { stage: string; range: string; factors: string })[];
    support: (Cited & { text: string })[];
    get_help: (Cited & { level: "clinician" | "emergency"; text: string })[];
  };
};

type Personal = {
  recorded: boolean;
  instructions: Entry[]; // clinician-entered first
  warnings: { rule: string; text: string; sources: { publisher: string; title: string; url: string }[]; flags: number[] }[];
};

const CATEGORY: Record<string, string> = { diet: "Diet", activity: "Activity", habit: "Habit", medication_timing: "Medicine timing" };
const failed = "We couldn’t load the condition library. Check that the local API is running, then try again.";

function Cites({ ids, doc }: { ids: string[]; doc: Doc }) {
  return <sup className="cites">{ids.map(id => { const n = doc.sources.findIndex(s => s.id === id) + 1;
    return <a key={id} href={`#source-${id}`} aria-label={`Source ${n}: ${doc.sources[n - 1]?.title}`}>[{n}]</a>; })}</sup>;
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return <section className="card guide-section"><h2>{title}</h2>{children}</section>;
}

// Personal layer: care team instructions come before any general content.
function ForYou({ personal }: { personal: Personal }) {
  const { instructions, warnings } = personal;
  return <>
    {instructions.length > 0 && <section className="card guide-section care-team"><h2><Stethoscope size={18}/> From your care team</h2><ul className="guide-list">
      {instructions.map(x => <li key={x.id}>{x.text} <span className={`status-chip ${x.provenance === "clinician_entered" ? "complete" : ""}`}>{x.provenance === "clinician_entered" ? "Entered by clinician" : "Entered by patient"}</span></li>)}
    </ul></section>}
    {warnings.length > 0 && <section className="card guide-section for-you" id="for-you"><h2><HeartHandshake size={18}/> Notes for you</h2><p className="field-hint">Based on the details you’ve recorded. These never replace your clinician’s advice.</p><ul className="guide-list">
      {warnings.map(w => <li key={w.rule}>{w.text}{w.sources.length > 0 && <span className="why">Source: {w.sources.map((r, i) => <Fragment key={r.url}>{i > 0 && ", "}<a href={r.url} target="_blank" rel="noopener noreferrer">{r.publisher}: {r.title}</a></Fragment>)}</span>}</li>)}
    </ul></section>}
    {instructions.length + warnings.length === 0 && <p className="field-hint personal-empty">Add your medicines and other details in <Link href="/care">Care details</Link> to see notes for you here.</p>}
  </>;
}

function Guide({ doc, personal }: { doc: Doc; personal: Personal | null }) {
  const s = doc.sections;
  const flagged = new Set(personal?.warnings.flatMap(w => w.flags));
  const managed = doc.framing === "management";
  const help = (level: "emergency" | "clinician") => s.get_help.filter(h => h.level === level);
  return <>
    {personal && <ForYou personal={personal}/>}
    {doc.review.status === "unreviewed" && <div className="review-banner" role="note"><AlertTriangle size={18}/><p><strong>General information, not yet reviewed by a clinician.</strong> It doesn’t replace your care team’s advice, and their instructions always come first. <a href="#get-help">See when to get help</a>.</p></div>}
    <Section title="What’s happening in your body"><ul className="guide-list">{s.body.map((x, i) => <li key={i}>{x.text}<Cites ids={x.cite} doc={doc}/></li>)}</ul></Section>
    <Section title="Changes you may notice"><ul className="guide-list">{s.changes.map((x, i) => <li key={i}>{x.text}<Cites ids={x.cite} doc={doc}/></li>)}</ul></Section>
    <Section title="Symptoms and why they happen"><dl className="guide-pairs">{s.symptoms.map((x, i) => <Fragment key={i}><dt>{x.symptom}</dt><dd>{x.why}<Cites ids={x.cite} doc={doc}/></dd></Fragment>)}</dl></Section>
    <Section title="Do, eat, and avoid — and why"><div className="do-avoid">{(["do", "avoid"] as const).map(kind => <div key={kind}><h3>{kind === "do" ? "Do" : "Avoid"}</h3><ul className="guide-list">{s.do_avoid.map((x, i) => ({ x, i })).filter(({ x }) => x.kind === kind).map(({ x, i }) => <li key={i}><strong>{x.action}</strong> <span className="status-chip">{CATEGORY[x.category]}</span>{flagged.has(i) && <a className="check-chip" href="#for-you">Check with your clinician</a>}<span className="why">{x.why}<Cites ids={x.cite} doc={doc}/></span></li>)}</ul></div>)}</div></Section>
    <Section title={managed ? "Your ongoing routine" : "How long recovery takes"}><ol className="timeline">{s.timeline.map((x, i) => <li key={i}><strong>{x.stage}</strong> <span className="status-chip complete">{x.range}</span><span className="why">{x.factors}<Cites ids={x.cite} doc={doc}/></span></li>)}</ol></Section>
    <Section title={managed ? "Staying well" : "Helping your recovery"}><ul className="guide-list">{s.support.map((x, i) => <li key={i}>{x.text}<Cites ids={x.cite} doc={doc}/></li>)}</ul></Section>
    <section className="card guide-section get-help" id="get-help"><h2>When to get help</h2>
      <h3 className="emergency"><Siren size={17}/> Seek emergency care now</h3><ul className="guide-list">{help("emergency").map((x, i) => <li key={i}>{x.text}<Cites ids={x.cite} doc={doc}/></li>)}</ul>
      <h3><Phone size={16}/> Contact your clinician</h3><ul className="guide-list">{help("clinician").map((x, i) => <li key={i}>{x.text}<Cites ids={x.cite} doc={doc}/></li>)}</ul>
    </section>
    <section className="guide-sources"><h2>Sources</h2><ol>{doc.sources.map(x => <li key={x.id} id={`source-${x.id}`}>{x.publisher}: <a href={x.url} target="_blank" rel="noopener noreferrer">{x.title}</a></li>)}</ol></section>
  </>;
}

export function ConditionGuide() {
  const [list, setList] = useState<Summary[] | null>(null);
  const [recorded, setRecorded] = useState<string[]>([]);
  const [selected, setSelected] = useState("");
  const [doc, setDoc] = useState<Doc | null>(null);
  const [personal, setPersonal] = useState<Personal | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { void (async () => {
    try {
      const [conditions, diagnoses] = await Promise.all([careRequest<Summary[]>("conditions", "patient"), careRequest<Entry[]>("diagnoses", "patient")]);
      const mine = (diagnoses ?? []).map(d => d.condition_id ?? "");
      setRecorded(mine);
      // Recorded diagnoses first, then the rest of the library.
      const sorted = [...(conditions ?? [])].sort((a, b) => Number(mine.includes(b.condition_id)) - Number(mine.includes(a.condition_id)));
      setList(sorted);
      setSelected(sorted[0]?.condition_id ?? "");
    } catch { setList([]); setError(failed); }
  })(); }, []);
  useEffect(() => { if (!selected) return; setDoc(null); setPersonal(null); setError("");
    Promise.all([careRequest<Doc>(`conditions/${selected}`, "patient"), careRequest<Personal>(`conditions/${selected}/personal`, "patient")])
      .then(([d, p]) => { setDoc(d); setPersonal(p); }).catch(() => setError(failed)); }, [selected]);
  return <div className="guide">
    <div className="role-bar"><p className="field-hint">General explanations for diagnoses your care team has already made. The companion doesn’t diagnose, and it never suggests or changes medicines.</p></div>
    {list === null ? <p role="status">Loading the condition library…</p> : <div className="guide-picker" role="group" aria-label="Condition">
      {list.map(c => <button key={c.condition_id} type="button" aria-pressed={c.condition_id === selected} onClick={() => setSelected(c.condition_id)}><BookOpen size={15}/>{c.title}{recorded.includes(c.condition_id) && <span className="status-chip complete">Your diagnosis</span>}</button>)}
    </div>}
    {error && <div className="error" role="alert">{error}</div>}
    {selected && !doc && !error && <p role="status">Loading…</p>}
    {doc && <Guide doc={doc} personal={personal}/>}
  </div>;
}
