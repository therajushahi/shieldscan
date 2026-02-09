"use client";

import { Severity, Vulnerability } from "@/lib/types";

interface FilterBarProps {
  findings: Vulnerability[];
  activeSeverity: Severity | "ALL";
  setActiveSeverity: (s: Severity | "ALL") => void;
  activeCategory: string | "ALL";
  setActiveCategory: (c: string | "ALL") => void;
}

const severities: (Severity | "ALL")[] = [
  "ALL",
  "CRITICAL",
  "HIGH",
  "MEDIUM",
  "LOW",
];

const severityColors: Record<string, string> = {
  ALL: "bg-white/[0.06] text-white",
  CRITICAL:
    "bg-severity-critical/10 text-severity-critical border-severity-critical/20",
  HIGH: "bg-severity-high/10 text-severity-high border-severity-high/20",
  MEDIUM:
    "bg-severity-medium/10 text-severity-medium border-severity-medium/20",
  LOW: "bg-severity-low/10 text-severity-low border-severity-low/20",
};

export default function FilterBar({
  findings,
  activeSeverity,
  setActiveSeverity,
  activeCategory,
  setActiveCategory,
}: FilterBarProps) {
  const counts: Record<string, number> = { ALL: findings.length };
  const categories = new Set<string>();

  for (const f of findings) {
    counts[f.severity] = (counts[f.severity] || 0) + 1;
    categories.add(f.category);
  }

  const sortedCategories = Array.from(categories).sort();

  return (
    <div className="space-y-3">
      {/* Severity filters */}
      <div className="flex flex-wrap gap-2">
        {severities.map((s) => {
          const count = counts[s] || 0;
          const isActive = activeSeverity === s;
          return (
            <button
              key={s}
              onClick={() => setActiveSeverity(s)}
              className={`text-xs font-mono px-3 py-1.5 rounded-lg border transition-all ${
                isActive
                  ? `${severityColors[s]} border-current`
                  : "border-white/[0.06] text-text-muted hover:text-white hover:bg-white/[0.03]"
              }`}
            >
              {s}
              {count > 0 && (
                <span className="ml-1.5 opacity-60">{count}</span>
              )}
            </button>
          );
        })}
      </div>

      {/* Category filters */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => setActiveCategory("ALL")}
          className={`text-xs px-3 py-1 rounded-lg border transition-all ${
            activeCategory === "ALL"
              ? "border-white/20 bg-white/[0.06] text-white"
              : "border-white/[0.06] text-text-muted hover:text-white"
          }`}
        >
          All Categories
        </button>
        {sortedCategories.map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`text-xs px-3 py-1 rounded-lg border transition-all ${
              activeCategory === cat
                ? "border-white/20 bg-white/[0.06] text-white"
                : "border-white/[0.06] text-text-muted hover:text-white"
            }`}
          >
            {cat}
          </button>
        ))}
      </div>
    </div>
  );
}
