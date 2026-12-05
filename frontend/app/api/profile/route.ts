import { NextRequest, NextResponse } from "next/server";
export const dynamic = "force-dynamic";
async function proxy(request: NextRequest) {
  const host = request.headers.get("host") || "";
  if (!/^(localhost|127\.0\.0\.1|\[::1\])(:[0-9]{1,5})?$/.test(host)) return NextResponse.json({ detail: "Local demo only." }, { status: 403 });
  if (request.method === "PUT" && request.headers.get("origin") !== `http://${host}`) return NextResponse.json({ detail: "Invalid request origin." }, { status: 403 });
  const token = process.env.DEV_API_TOKEN;
  if (!token || token.length < 32) return NextResponse.json({ detail: "Local identity is not configured." }, { status: 503 });
  let body: string | undefined;
  if (request.method === "PUT") {
    if (!request.headers.get("content-type")?.startsWith("application/json")) return NextResponse.json({ detail: "JSON required." }, { status: 415 });
    // Stream with a hard cap instead of trusting Content-Length.
    const reader = request.body?.getReader();
    const chunks: Uint8Array[] = []; let length = 0;
    if (reader) { while (true) { const { done, value } = await reader.read(); if (done) break; length += value.length; if (length > 2048) { await reader.cancel(); return NextResponse.json({ detail: "Request too large." }, { status: 413 }); } chunks.push(value); } }
    body = Buffer.concat(chunks).toString("utf8");
  }
  try {
    const response = await fetch(`${process.env.API_BASE_URL || "http://127.0.0.1:8000"}/profiles/me`, {
      method: request.method, headers: { Authorization: `Bearer ${token}`, "Content-Type": "application/json" }, body, cache: "no-store", signal: AbortSignal.timeout(5000),
    });
    if (response.status >= 500) return NextResponse.json({ detail: "Profile service unavailable." }, { status: 503 });
    return new NextResponse(await response.text(), { status: response.status, headers: { "Content-Type": "application/json", "Cache-Control": "no-store" } });
  } catch { return NextResponse.json({ detail: "Profile service unavailable." }, { status: 503 }); }
}
export const GET = proxy;
export const PUT = proxy;
