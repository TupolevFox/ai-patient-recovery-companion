import type { NextConfig } from "next";
const dev = process.env.NODE_ENV === "development";
// shortcut: script-src allows inline scripts because Next's bootstrap scripts need a per-request nonce otherwise; move to a nonce-based CSP in proxy.ts before any deployment.
const csp = [
  "default-src 'self'", "base-uri 'self'", "object-src 'none'", "frame-ancestors 'none'", "form-action 'self'",
  `script-src 'self' 'unsafe-inline'${dev ? " 'unsafe-eval'" : ""}`, "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob:", "font-src 'self'", `connect-src 'self'${dev ? " ws://127.0.0.1:* ws://localhost:*" : ""}`,
].join("; ");
const config: NextConfig = {
  // Pin the root so a stray lockfile in a parent dir doesn't widen file watching.
  turbopack: { root: import.meta.dirname },
  poweredByHeader: false,
  async headers() {
    return [{ source: "/:path*", headers: [
      { key: "X-Content-Type-Options", value: "nosniff" },
      { key: "X-Frame-Options", value: "DENY" },
      { key: "Referrer-Policy", value: "no-referrer" },
      { key: "Cache-Control", value: "no-store" },
      { key: "Content-Security-Policy", value: csp },
      { key: "Permissions-Policy", value: "camera=(), microphone=(), geolocation=(), payment=(), usb=()" },
    ] }];
  },
};
export default config;
