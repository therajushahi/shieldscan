"use client";

import { Vulnerability } from "@/lib/types";
import SeverityBadge from "./SeverityBadge";

interface VulnDetailProps {
  vuln: Vulnerability;
}

export default function VulnDetail({ vuln }: VulnDetailProps) {
  return (
    <div className="p-6 rounded-xl border border-white/[0.06] bg-bg-card animate-fade-in">
      <div className="flex items-start justify-between gap-3 mb-4">
        <h3 className="text-lg font-semibold text-white">{vuln.name}</h3>
        <SeverityBadge severity={vuln.severity} />
      </div>

      <div className="space-y-4">
        <div>
          <span className="text-xs uppercase tracking-wider text-text-muted/60 block mb-1">
            Category
          </span>
          <span className="text-sm text-text">{vuln.category}</span>
        </div>

        <div>
          <span className="text-xs uppercase tracking-wider text-text-muted/60 block mb-1">
            Location
          </span>
          <code className="text-sm font-mono text-green bg-green/[0.06] px-2 py-1 rounded inline-block break-all">
            {vuln.location}
          </code>
        </div>

        <div>
          <span className="text-xs uppercase tracking-wider text-text-muted/60 block mb-1">
            Description
          </span>
          <p className="text-sm text-text leading-relaxed">
            {vuln.description}
          </p>
        </div>

        <div>
          <span className="text-xs uppercase tracking-wider text-text-muted/60 block mb-1">
            OWASP Mapping
          </span>
          <span className="text-sm text-text-muted">{vuln.owasp}</span>
        </div>

        <div>
          <span className="text-xs uppercase tracking-wider text-text-muted/60 block mb-1">
            CWE Reference
          </span>
          <span className="text-sm font-mono text-text-muted">{vuln.cwe}</span>
        </div>

        <div className="p-4 rounded-lg bg-green/[0.04] border border-green/20">
          <span className="text-xs uppercase tracking-wider text-green/80 block mb-2">
            Recommended Fix
          </span>
          <p className="text-sm text-text leading-relaxed">{vuln.fix}</p>
        </div>
      </div>
    </div>
  );
}
