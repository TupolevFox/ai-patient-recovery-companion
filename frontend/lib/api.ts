export type Profile = { id: string; display_name: string; created_at: string; updated_at: string; provenance: string };
export class ApiError extends Error { constructor(public status: number, message: string) { super(message); } }
export async function profileRequest(method: "GET" | "PUT" = "GET", displayName?: string): Promise<Profile | null> {
  const response = await fetch("/api/profile", { method, cache: "no-store", headers: { "Content-Type": "application/json" }, ...(method === "PUT" ? { body: JSON.stringify({ display_name: displayName }) } : {}) });
  if (response.status === 404 && method === "GET") return null;
  if (!response.ok) throw new ApiError(response.status, response.status === 422 ? "Enter a name between 1 and 80 characters." : "We couldn’t connect to your profile. Check that the local API and database are running, then try again.");
  return response.json();
}

export type Role = "patient" | "clinician";
// Version 1 library; ids match backend/app/schemas/care.py.
export const CONDITIONS = {
  iron_deficiency_anemia: "Iron-deficiency anemia",
  type_2_diabetes: "Type 2 diabetes",
  hypertension: "Hypertension",
  pneumonia_community_home: "Pneumonia (treated at home)",
  appendectomy_laparoscopic: "Recovery after laparoscopic appendectomy",
} as const;
export type Entry = { id: string; provenance: "clinician_entered" | "patient_entered"; created_at: string; updated_at: string; [field: string]: string | null };

const careErrors: Record<number, string> = {
  403: "This was entered by a clinician. Switch to the clinician view to change it.",
  409: "That condition is already recorded.",
  413: "That entry is too long.",
};

export async function careRequest<T>(path: string, role: Role, method = "GET", body?: object): Promise<T | null> {
  const response = await fetch(`/api/care/${path}`, { method, cache: "no-store", headers: { "Content-Type": "application/json", "X-Demo-Role": role }, ...(body ? { body: JSON.stringify(body) } : {}) });
  if (response.status === 204 || (response.status === 404 && method === "GET")) return null;
  if (response.ok) return response.json();
  if (response.status === 422) {
    const first = (await response.json().catch(() => null))?.detail?.[0];
    throw new ApiError(422, first ? `${String(first.loc?.at(-1) ?? "Entry").replaceAll("_", " ")}: ${first.msg}` : "Some details aren’t valid.");
  }
  throw new ApiError(response.status, careErrors[response.status] ?? "We couldn’t reach your care details. Check that the local API is running, then try again.");
}
