export type Severity = "CRITICAL" | "HIGH" | "MEDIUM" | "LOW";

export interface Vulnerability {
  id: string;
  name: string;
  severity: Severity;
  category: string;
  description: string;
  location: string;
  cwe: string;
  fix: string;
  owasp: string;
}

export interface HiddenFinding {
  id: string;
  name: string;
  severity: Severity;
  category: string;
  description: string;
}

export interface ScanResult {
  url: string;
  score: number;
  findings: Vulnerability[];
  hiddenCount: number;
  timestamp: Date;
}
