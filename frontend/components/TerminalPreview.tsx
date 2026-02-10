"use client";

import { useEffect, useState } from "react";

const lines = [
  { text: "$ shieldscan https://example.com", color: "text-white", delay: 0 },
  { text: "", color: "", delay: 200 },
  {
    text: "  Initializing scan engine...",
    color: "text-text-muted",
    delay: 400,
  },
  {
    text: "  Target: https://example.com",
    color: "text-text-muted",
    delay: 600,
  },
  { text: "", color: "", delay: 800 },
  {
    text: "  [CRITICAL] SQL Injection found in /api/users",
    color: "text-severity-critical",
    delay: 1000,
  },
  {
    text: "  [HIGH]     Stored XSS in /comments endpoint",
    color: "text-severity-high",
    delay: 1200,
  },
  {
    text: "  [HIGH]     JWT accepts 'none' algorithm",
    color: "text-severity-high",
    delay: 1400,
  },
  {
    text: "  [MEDIUM]   CORS wildcard with credentials",
    color: "text-severity-medium",
    delay: 1600,
  },
  {
    text: "  [MEDIUM]   Missing Content-Security-Policy",
    color: "text-severity-medium",
    delay: 1800,
  },
  {
    text: "  [LOW]      Directory listing on /assets",
    color: "text-[#30D158]",
    delay: 2000,
  },
  { text: "", color: "", delay: 2200 },
  {
    text: "  +8 advanced findings (unlock full report)",
    color: "text-severity-high",
    delay: 2400,
  },
  { text: "", color: "", delay: 2600 },
  {
    text: "  Scan complete: 6 findings | Score: 38/100",
    color: "text-green",
    delay: 2800,
  },
];

export default function TerminalPreview() {
  const [visibleLines, setVisibleLines] = useState(0);

  useEffect(() => {
    const timers = lines.map((line, i) =>
      setTimeout(() => setVisibleLines(i + 1), line.delay + 500)
    );
    return () => timers.forEach(clearTimeout);
  }, []);

  return (
    <section className="px-6 pb-20">
      <div className="max-w-3xl mx-auto animate-fade-in delay-4">
        <div className="rounded-xl border border-white/[0.06] overflow-hidden">
          {/* macOS title bar */}
          <div className="flex items-center gap-2 px-4 py-3 bg-white/[0.02] border-b border-white/[0.06]">
            <div className="w-3 h-3 rounded-full bg-[#FF5F57]" />
            <div className="w-3 h-3 rounded-full bg-[#FEBC2E]" />
            <div className="w-3 h-3 rounded-full bg-[#28C840]" />
            <span className="text-xs text-text-muted ml-2 font-mono">
              shieldscan — bash
            </span>
          </div>

          {/* Terminal content */}
          <div className="p-5 font-mono text-sm leading-relaxed min-h-[360px] bg-[#0A0C0F]">
            {lines.slice(0, visibleLines).map((line, i) => (
              <div key={i} className={`${line.color} ${!line.text ? "h-4" : ""}`}>
                {line.text && (
                  <>
                    {line.text}
                    {line.text.includes("advanced findings") && " \uD83D\uDD12"}
                  </>
                )}
              </div>
            ))}
            {visibleLines < lines.length && (
              <span className="inline-block w-2 h-4 bg-green cursor-blink" />
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
