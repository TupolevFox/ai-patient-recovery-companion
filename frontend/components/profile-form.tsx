"use client";
import { FormEvent, useState } from "react";
import { ArrowRight, LoaderCircle } from "lucide-react";
import { Profile, profileRequest } from "@/lib/api";
export function ProfileForm({ profile, onSaved }: { profile: Profile | null; onSaved: (profile: Profile) => void }) {
  const [name, setName] = useState(profile?.display_name ?? "");
  const [consent, setConsent] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  async function submit(event: FormEvent) {
    event.preventDefault(); if (!consent || !name.trim()) return;
    setSaving(true); setError("");
    try { const result = await profileRequest("PUT", name.trim()); if (result) onSaved(result); }
    catch (error) { setError(error instanceof Error ? error.message : "Unable to save. Please try again."); }
    finally { setSaving(false); }
  }
  return <form onSubmit={submit} className="profile-form">
    <label htmlFor="display-name">What should we call you?</label>
    <input id="display-name" value={name} onChange={e => setName(e.target.value)} required maxLength={80} autoComplete="off" placeholder="e.g. Alex (fictional name)" aria-describedby="name-help" />
    <p id="name-help" className="field-hint">Use a fictional name. No date of birth, email, or health details needed.</p>
    <label className="check-label"><input type="checkbox" checked={consent} onChange={e => setConsent(e.target.checked)} required /> <span>I understand this is a local demonstration and will use synthetic information only.</span></label>
    {error && <p role="alert" className="error">{error}</p>}
    <button className="button primary" disabled={saving || !consent || !name.trim()} type="submit">{saving ? <><LoaderCircle size={18} className="spin" /> Saving profile…</> : <>{profile ? "Save changes" : "Create my demo profile"}<ArrowRight size={18}/></>}</button>
    <p className="field-hint">Your profile is saved to the local application database.</p>
  </form>;
}
