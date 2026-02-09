"use client";

import { Vulnerability } from "@/lib/types";
import SeverityBadge from "./SeverityBadge";

interface VulnCardProps {
  vuln: Vulnerability;
  isSelected: boolean;
  onClick: () => void;
  index: number;
}

export default function VulnCard({
  vuln,
  isSelected,
  onClick,
  index,
}: VulnCardProps) {
  return (
    <button
      onClick={onClick}
      className={`w-full text-left p-4 rounded-lg border transition-all ${
        isSelected
          ? "border-green/30 bg-green/[0.04]"
          : "border-white/[0.06] bg-bg-card hover:bg-white/[0.03]"
      }`}
      style={{ animationDelay: `${index * 40}ms` }}
    >
      <div className="flex items-start justify-between gap-3 mb-2">
        <span className="text-sm font-medium text-white leading-tight">
          {vuln.name}
        </span>
        <SeverityBadge severity={vuln.severity} size="xs" />
      </div>
      <div className="flex items-center gap-2">
        <span className="text-xs text-text-muted">{vuln.category}</span>
        <span className="text-text-muted/30">&middot;</span>
        <span className="text-xs text-text-muted font-mono">{vuln.cwe}</span>
      </div>
    </button>
  );
}
