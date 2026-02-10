"use client";

import { useState, useEffect, useCallback } from "react";
import Link from "next/link";
import { Vulnerability, Severity } from "@/lib/types";
import { vulnerabilities } from "@/lib/vulnerabilities";
import { hiddenFindings } from "@/lib/hidden-findings";
import ScanInput from "@/components/ScanInput";
import ScanProgress from "@/components/ScanProgress";
import ScoreRing from "@/components/ScoreRing";
import SeverityBadge from "@/components/SeverityBadge";
import VulnCard from "@/components/VulnCard";
import VulnDetail from "@/components/VulnDetail";
import FilterBar from "@/components/FilterBar";
import HiddenFindings from "@/components/HiddenFindings";

function shuffleAndPick<T>(arr: T[], min: number, max: number): T[] {
  const shuffled = [...arr].sort(() => Math.random() - 0.5);
  const count = Math.floor(Math.random() * (max - min + 1)) + min;
  return shuffled.slice(0, count);
}

function calculateScore(findings: Vulnerability[]): number {
  let deduction = 0;
  for (const f of findings) {
    if (f.severity === "CRITICAL") deduction += 15;
    else if (f.severity === "HIGH") deduction += 10;
    else if (f.severity === "MEDIUM") deduction += 5;
    else deduction += 2;
  }
  return Math.max(0, Math.min(100, 100 - deduction));
}

export default function DemoPage() {
  const [url, setUrl] = useState("https://example.com");
  const [isScanning, setIsScanning] = useState(false);
  const [progress, setProgress] = useState(0);
  const [findings, setFindings] = useState<Vulnerability[]>([]);
  const [selectedVuln, setSelectedVuln] = useState<Vulnerability | null>(null);
  const [scanComplete, setScanComplete] = useState(false);
  const [activeSeverity, setActiveSeverity] = useState<Severity | "ALL">(
    "ALL"
  );
  const [activeCategory, setActiveCategory] = useState<string>("ALL");
  const [hiddenResults, setHiddenResults] = useState(
    hiddenFindings.slice(0, 8)
  );

  const startScan = useCallback(() => {
    if (!url.trim() || isScanning) return;

    setIsScanning(true);
    setProgress(0);
    setFindings([]);
    setSelectedVuln(null);
    setScanComplete(false);
    setActiveSeverity("ALL");
    setActiveCategory("ALL");

    // Pick random hidden findings (5-12)
    setHiddenResults(shuffleAndPick(hiddenFindings, 5, 12));
  }, [url, isScanning]);

  useEffect(() => {
    if (!isScanning) return;

    let current = 0;
    const interval = setInterval(() => {
      current += Math.random() * 6 + 2;
      if (current >= 100) {
        current = 100;
        clearInterval(interval);

        setTimeout(() => {
          const picked = shuffleAndPick(vulnerabilities, 10, 18);
          // Sort by severity
          const order: Record<Severity, number> = {
            CRITICAL: 0,
            HIGH: 1,
            MEDIUM: 2,
            LOW: 3,
          };
          picked.sort((a, b) => order[a.severity] - order[b.severity]);

          setFindings(picked);
          setSelectedVuln(picked[0]);
          setIsScanning(false);
          setScanComplete(true);
        }, 300);
      }
      setProgress(Math.min(current, 100));
    }, 60);

    return () => clearInterval(interval);
  }, [isScanning]);

  const severityCounts: Record<Severity, number> = {
    CRITICAL: 0,
    HIGH: 0,
    MEDIUM: 0,
    LOW: 0,
  };
  for (const f of findings) {
    severityCounts[f.severity]++;
  }

  const filteredFindings = findings.filter((f) => {
    if (activeSeverity !== "ALL" && f.severity !== activeSeverity) return false;
    if (activeCategory !== "ALL" && f.category !== activeCategory) return false;
    return true;
  });

  const score = calculateScore(findings);

  return (
    <div className="min-h-screen">
      {/* Nav */}
      <nav className="border-b border-white/[0.06] bg-bg/80 backdrop-blur-md sticky top-0 z-50">
        <div className="max-w-6xl mx-auto px-6 h-14 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-3">
            <div className="w-7 h-7 rounded-md bg-green flex items-center justify-center">
              <span className="text-bg font-bold text-xs">S</span>
            </div>
            <span className="font-semibold text-white">ShieldScan</span>
            <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/[0.06] text-text-muted">
              demo
            </span>
          </Link>
          <Link
            href="/"
            className="text-sm text-text-muted hover:text-white transition-colors"
          >
            &larr; Back
          </Link>
        </div>
      </nav>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {/* Scan Input */}
        <div className="max-w-2xl mx-auto mb-8">
          <ScanInput
            url={url}
            setUrl={setUrl}
            onScan={startScan}
            isScanning={isScanning}
          />
        </div>

        {/* Scanning Progress */}
        {isScanning && (
          <div className="max-w-2xl mx-auto mb-8">
            <ScanProgress progress={progress} />
          </div>
        )}

        {/* Results */}
        {scanComplete && findings.length > 0 && (
          <div className="space-y-6 animate-fade-in">
            {/* Score Summary */}
            <div className="flex flex-col sm:flex-row items-center gap-8 p-6 rounded-xl border border-white/[0.06] bg-bg-card">
              <ScoreRing score={score} />
              <div className="flex-1">
                <h2 className="text-lg font-semibold text-white mb-3">
                  Security Score
                </h2>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  {(
                    ["CRITICAL", "HIGH", "MEDIUM", "LOW"] as Severity[]
                  ).map((s) => (
                    <div
                      key={s}
                      className="text-center p-2 rounded-lg bg-white/[0.02]"
                    >
                      <div className="text-xl font-bold text-white">
                        {severityCounts[s]}
                      </div>
                      <SeverityBadge severity={s} size="xs" />
                    </div>
                  ))}
                </div>
              </div>
            </div>

            {/* Filter Bar */}
            <FilterBar
              findings={findings}
              activeSeverity={activeSeverity}
              setActiveSeverity={setActiveSeverity}
              activeCategory={activeCategory}
              setActiveCategory={setActiveCategory}
            />

            {/* Finding count */}
            <div className="text-sm font-mono text-text-muted">
              {filteredFindings.length} of {findings.length} findings
            </div>

            {/* Vuln List + Detail */}
            <div className="grid grid-cols-1 lg:grid-cols-5 gap-6">
              {/* Left: list */}
              <div className="lg:col-span-2 space-y-2 max-h-[600px] overflow-y-auto pr-1">
                {filteredFindings.map((vuln, i) => (
                  <VulnCard
                    key={vuln.id}
                    vuln={vuln}
                    isSelected={selectedVuln?.id === vuln.id}
                    onClick={() => setSelectedVuln(vuln)}
                    index={i}
                  />
                ))}
                {filteredFindings.length === 0 && (
                  <div className="text-center py-8 text-text-muted text-sm">
                    No findings match the selected filters.
                  </div>
                )}
              </div>

              {/* Right: detail */}
              <div className="lg:col-span-3 lg:sticky lg:top-20 lg:self-start">
                {selectedVuln ? (
                  <VulnDetail vuln={selectedVuln} />
                ) : (
                  <div className="p-6 rounded-xl border border-white/[0.06] bg-bg-card text-center">
                    <p className="text-text-muted text-sm">
                      Select a finding to view details
                    </p>
                  </div>
                )}
              </div>
            </div>

            {/* Hidden Findings */}
            <HiddenFindings findings={hiddenResults} />
          </div>
        )}
      </main>
    </div>
  );
}
