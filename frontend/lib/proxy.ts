import { NextRequest, NextResponse } from "next/server";

const reject = (detail: string, status: number) => NextResponse.json({ detail }, { status });

// Forwards one fixed API path with the local-only, same-origin, size, and timeout checks.
export async function forward(request: NextRequest, path: string, maxBytes = 2048) {
  const host = request.headers.get("host") || "";
  if (!/^(localhost|127\.0\.0\.1|\[::1\])(:[0-9]{1,5})?$/.test(host)) return reject("Local demo only.", 403);
  if (request.method !== "GET" && request.headers.get("origin") !== `http://${host}`) return reject("Invalid request origin.", 403);
  const token = process.env.DEV_API_TOKEN;
  if (!token || token.length < 32) return reject("Local identity is not configured.", 503);
  let body: string | undefined;
  if (request.method === "PUT" || request.method === "POST") {
    if (!request.headers.get("content-type")?.startsWith("application/json")) return reject("JSON required.", 415);
    // Stream with a hard cap instead of trusting Content-Length.
    const reader = request.body?.getReader();
    const chunks: Uint8Array[] = []; let length = 0;
    if (reader) { while (true) { const { done, value } = await reader.read(); if (done) break; length += value.length; if (length > maxBytes) { await reader.cancel(); return reject("Request too large.", 413); } chunks.push(value); } }
    body = Buffer.concat(chunks).toString("utf8");
  }
  const headers: Record<string, string> = { Authorization: `Bearer ${token}`, "Content-Type": "application/json" };
  const role = request.headers.get("x-demo-role");
  if (role) headers["X-Demo-Role"] = role; // validated by the API
  try {
    const response = await fetch(`${process.env.API_BASE_URL || "http://127.0.0.1:8000"}/${path}`, {
      method: request.method, headers, body, cache: "no-store", signal: AbortSignal.timeout(5000),
    });
    if (response.status >= 500) return reject("Service unavailable.", 503);
    return new NextResponse(response.status === 204 ? null : await response.text(), { status: response.status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  } catch { return reject("Service unavailable.", 503); }
}
