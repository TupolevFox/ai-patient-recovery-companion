"use client";
import { useRef, useState } from "react";
import { Download, LoaderCircle, ShieldCheck, Trash2 } from "lucide-react";
import { careRequest } from "@/lib/api";

// Privacy controls: a copy of everything stored for this identity, or delete all of it.
export function YourData({ onDeleted }: { onDeleted: () => void }) {
  const [busy, setBusy] = useState<"" | "export" | "delete">("");
  const [confirming, setConfirming] = useState(false);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const trigger = useRef<HTMLButtonElement>(null);
  async function run(kind: "export" | "delete", action: () => Promise<void>) {
    setBusy(kind); setError(""); setMessage("");
    try { await action(); } catch (e) { setError(e instanceof Error ? e.message : "Something went wrong. Please try again."); }
    finally { setBusy(""); }
  }
  const download = () => run("export", async () => {
    const data = await careRequest<object>("my-data", "patient");
    const url = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: "application/json" }));
    Object.assign(document.createElement("a"), { href: url, download: `recovery-companion-data-${new Date().toISOString().slice(0, 10)}.json` }).click();
    setTimeout(() => URL.revokeObjectURL(url));
    setMessage("Your data file has been downloaded.");
  });
  const remove = () => run("delete", async () => {
    await careRequest("my-data", "patient", "DELETE");
    setConfirming(false); onDeleted();
    setMessage("All your data has been deleted.");
  });
  const cancel = () => { setConfirming(false); trigger.current?.focus(); };
  return <section className="card form-card your-data" aria-labelledby="your-data-title">
    <span className="section-icon"><ShieldCheck size={24}/></span>
    <h2 id="your-data-title">Your data</h2>
    <p>Everything you enter is kept in this app’s local database, under your identity only. Nobody else can see it.</p>
    <div className="data-actions">
      <div>
        <h3>Download a copy</h3>
        <p className="field-hint">One file with your profile, care details, plans, ticked steps and check-ins. Anyone who can open the file can read it, so keep it somewhere private.</p>
        <button type="button" className="button secondary" onClick={download} disabled={!!busy}>{busy === "export" ? <LoaderCircle size={16} className="spin"/> : <Download size={16}/>} Download my data</button>
      </div>
      <div>
        <h3>Delete everything</h3>
        <p className="field-hint">Removes your profile, care details (including entries added in the clinician view), plans, ticked steps and check-ins. This can’t be undone, so download a copy first if you want one.</p>
        <button ref={trigger} type="button" className="button secondary danger-outline" onClick={() => { setConfirming(true); setMessage(""); }} disabled={!!busy} aria-expanded={confirming} aria-controls="delete-confirm"><Trash2 size={16}/> Delete all my data</button>
        {confirming && <div id="delete-confirm" className="delete-confirm" role="group" aria-labelledby="delete-confirm-title">
          <p id="delete-confirm-title"><strong>Delete all your data?</strong> Everything listed above will be removed for good.</p>
          <button type="button" className="button danger" onClick={remove} disabled={!!busy}>{busy === "delete" && <LoaderCircle size={16} className="spin"/>} Yes, delete everything</button>
          <button type="button" className="button secondary" onClick={cancel} autoFocus>Cancel</button>
        </div>}
      </div>
    </div>
    {message && <p role="status" className="field-hint">{message}</p>}
    {error && <p role="alert" className="error">{error}</p>}
  </section>;
}
