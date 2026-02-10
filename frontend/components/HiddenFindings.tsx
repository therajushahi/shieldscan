"use client";

import { useState } from "react";
import { HiddenFinding, Severity } from "@/lib/types";

const dotColorMap: Record<Severity, string> = {
  CRITICAL: "bg-severity-critical",
  HIGH: "bg-severity-high",
  MEDIUM: "bg-severity-medium",
  LOW: "bg-severity-low",
};

interface HiddenFindingsProps {
  findings: HiddenFinding[];
}

export default function HiddenFindings({ findings }: HiddenFindingsProps) {
  const [expanded, setExpanded] = useState(false);

  const criticalCount = findings.filter(
    (f) => f.severity === "CRITICAL"
  ).length;
  const highCount = findings.filter((f) => f.severity === "HIGH").length;

  return (
    <div className="rounded-xl border border-severity-high/30 bg-severity-high/[0.02] overflow-hidden animate-fade-in">
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full p-5 flex items-center justify-between text-left hover:bg-severity-high/[0.03] transition-colors"
      >
        <div className="flex items-center gap-3">
          <span className="text-lg">{"\uD83D\uDD12"}</span>
          <div>
            <span className="text-sm font-semibold text-white">
              +{findings.length} Additional Findings Detected
            </span>
            <div className="flex items-center gap-3 mt-1">
              {criticalCount > 0 && (
                <span className="text-xs text-severity-critical font-mono">
                  {criticalCount} critical
                </span>
              )}
              {highCount > 0 && (
                <span className="text-xs text-severity-high font-mono">
                  {highCount} high
                </span>
              )}
            </div>
          </div>
        </div>
        <svg
          className={`w-5 h-5 text-text-muted transition-transform ${
            expanded ? "rotate-180" : ""
          }`}
          fill="none"
          viewBox="0 0 24 24"
          stroke="currentColor"
          strokeWidth={2}
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            d="M19 9l-7 7-7-7"
          />
        </svg>
      </button>

      {expanded && (
        <div className="px-5 pb-5 space-y-2 animate-fade-in">
          {findings.map((f) => (
            <div
              key={f.id}
              className="flex items-center justify-between p-3 rounded-lg bg-white/[0.02] border border-white/[0.04]"
            >
              <div className="flex items-center gap-3">
                <span
                  className={`w-2 h-2 rounded-full ${dotColorMap[f.severity]}`}
                />
                <span className="text-sm text-text-muted">{f.name}</span>
              </div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-white/[0.06] text-text-muted/60 border border-white/[0.06]">
                LOCKED
              </span>
            </div>
          ))}

          {/* CTA */}
          <div className="mt-4 p-5 rounded-xl border border-green/20 bg-green/[0.03] text-center">
            <h4 className="text-base font-semibold text-white mb-2">
              Need a deeper security assessment?
            </h4>
            <p className="text-sm text-text-muted mb-4 max-w-md mx-auto">
              Get expert help with cloud misconfigurations, API security,
              infrastructure hardening, and comprehensive penetration testing.
            </p>
            <a
              href="https://rajushahi.com"
              target="_blank"
              rel="noopener noreferrer"
              className="inline-block px-6 py-2.5 rounded-lg bg-green hover:bg-green-dark text-bg font-semibold text-sm transition-colors"
            >
              Get Expert Help &rarr; rajushahi.com
            </a>
            <p className="text-xs text-text-muted/60 mt-3">
              13+ years Cloud Native & DevSecOps &middot; Enterprise security
              consulting
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
