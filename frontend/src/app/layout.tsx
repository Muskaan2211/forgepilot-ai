import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "ForgePilot AI | Engineering Command Center",
  description: "Multi-agent engineering assistant with repository-aware RAG, evaluation gates, memory, tracing, and human approvals.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return <html lang="en"><body>{children}</body></html>;
}
