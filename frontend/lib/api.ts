export type Profile = { id: string; display_name: string; created_at: string; updated_at: string; provenance: string };
export class ApiError extends Error { constructor(public status: number, message: string) { super(message); } }
export async function profileRequest(method: "GET" | "PUT" = "GET", displayName?: string): Promise<Profile | null> {
  const response = await fetch("/api/profile", { method, cache: "no-store", headers: { "Content-Type": "application/json" }, ...(method === "PUT" ? { body: JSON.stringify({ display_name: displayName }) } : {}) });
  if (response.status === 404 && method === "GET") return null;
  if (!response.ok) throw new ApiError(response.status, response.status === 422 ? "Enter a name between 1 and 80 characters." : "We couldn’t connect to your profile. Check that the local API and database are running, then try again.");
  return response.json();
}
