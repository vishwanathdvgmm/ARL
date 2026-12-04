import type { Metadata } from "next";
import Link from "next/link";
import type { ReactNode } from "react";

import "./globals.css";

export const metadata: Metadata = {
  title: "AI Research Laboratory (ARL)",
  description:
    "Open-source, evidence-backed, reproducible multi-agent scientific research platform.",
};

export default function RootLayout({ children }: Readonly<{ children: ReactNode }>) {
  return (
    <html lang="en">
      <body>
        <a href="#main-content" className="skip-link">
          Skip to main content
        </a>
        <div className="shell">
          <header className="header">
            <div className="header-inner">
              <div className="brand">
                <span className="brand-title">AI Research Laboratory (ARL)</span>
                <span className="brand-subtitle">Phase 1 Foundation — Local-First Workspace</span>
              </div>
              <nav className="nav" aria-label="Primary navigation">
                <Link href="/" className="nav-link">
                  System Status
                </Link>
                <Link href="/architecture" className="nav-link">
                  Architecture &amp; Scope
                </Link>
              </nav>
            </div>
          </header>
          <main id="main-content" className="main">
            {children}
          </main>
          <footer className="footer">
            <div className="footer-inner">
              <span>AI Research Laboratory (ARL) — Apache-2.0</span>
              <span>Pre-research foundation: system liveness, readiness &amp; version telemetry</span>
            </div>
          </footer>
        </div>
      </body>
    </html>
  );
}
