import { Severity } from "@/lib/types";

const colorMap: Record<Severity, string> = {
  CRITICAL: "bg-severity-critical/15 text-severity-critical border-severity-critical/30",
  HIGH: "bg-severity-high/15 text-severity-high border-severity-high/30",
  MEDIUM: "bg-severity-medium/15 text-severity-medium border-severity-medium/30",
  LOW: "bg-severity-low/15 text-severity-low border-severity-low/30",
};

const dotColorMap: Record<Severity, string> = {
  CRITICAL: "bg-severity-critical",
  HIGH: "bg-severity-high",
  MEDIUM: "bg-severity-medium",
  LOW: "bg-severity-low",
};

export default function SeverityBadge({
  severity,
  size = "sm",
}: {
  severity: Severity;
  size?: "sm" | "xs";
}) {
  const isXs = size === "xs";
  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border font-mono font-medium ${colorMap[severity]} ${
        isXs ? "text-[10px] px-2 py-0.5" : "text-xs px-2.5 py-1"
      }`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${dotColorMap[severity]}`} />
      {severity}
    </span>
  );
}
