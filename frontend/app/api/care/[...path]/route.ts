import { NextRequest, NextResponse } from "next/server";
import { forward } from "@/lib/proxy";
export const dynamic = "force-dynamic";
// Only these fixed API paths are reachable through the proxy.
const allowed = /^((diagnoses|medications|instructions)(\/[0-9a-f-]{36})?|context\/me|my-data|conditions(\/[a-z0-9_]{1,40}(\/personal)?)?|plans(\/[a-z0-9_]{1,40}(\/checks|\/check-ins(\/\d{4}-\d{2}-\d{2})?)?)?)$/;
async function proxy(request: NextRequest, { params }: { params: Promise<{ path: string[] }> }) {
  const path = (await params).path.join("/");
  if (!allowed.test(path)) return NextResponse.json({ detail: "Not found." }, { status: 404 });
  return forward(request, path, 8192); // room for 1,500 non-Latin characters (up to 4 bytes each in UTF-8)
}
export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const DELETE = proxy;
