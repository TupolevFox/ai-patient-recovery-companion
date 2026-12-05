import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = { title: "Recovery Companion", description: "Understand your care. Take recovery one step at a time. Synthetic local demonstration." };
export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
