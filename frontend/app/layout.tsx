import type { Metadata } from "next";
import "@fontsource-variable/inter";
import "@fontsource/jetbrains-mono/400.css";
import "@xyflow/react/dist/style.css";
import "./style.css";
export const metadata: Metadata = {
  title: "SwarmX · Orchestration studio",
  description: "Individual intelligence. Collective power.",
  openGraph: {
    title: "SwarmX",
    description: "Build, run and inspect collaborative agent workflows.",
  },
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
