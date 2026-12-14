import { NextRequest } from "next/server";
import { forward } from "@/lib/proxy";
export const dynamic = "force-dynamic";
const proxy = (request: NextRequest) => forward(request, "profiles/me");
export const GET = proxy;
export const PUT = proxy;
