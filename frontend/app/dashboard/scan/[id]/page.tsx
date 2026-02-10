"use client";

import { useState, useEffect, useRef } from "react";
import { useRouter, useParams } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/lib/auth-context";
import { api, ScanDetailResponse, FindingResponse, ApiError } from "@/lib/api";
import { Severity } from "@/lib/types";
import Navbar from "@/components/Navbar";
import ScoreRing from "@/components/ScoreRing";
import SeverityBadge from "@/components/SeverityBadge";

const FRAMEWORK_LABELS: Record<string, string> = {
  nextjs: "Next.js",
  express: "Express",
  django: "Django",
  flask: "Flask",
  rails: "Rails",
  laravel: "Laravel",
  wordpress: "WordPress",
  static: "Static Site",
  unknown: "Unknown",
};

export default function ScanDetailPage() {
  const params = useParams();
  const scanId = params.id as string;
  const { isAuthenticated, isLoading: authLoading, user } = useAuth();
  const router = useRouter();

  const [scan, setScan] = useState<ScanDetailResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [rescanning, setRescanning] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const [selectedFinding, setSelectedFinding] =
    useState<FindingResponse | null>(null);
  const [filter, setFilter] = useState<string>("all");
  const eventSourceRef = useRef<EventSource | null>(null);

  const isPro = user?.is_pro || false;

  useEffect(() => {
    if (!authLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, authLoading, router]);

  useEffect(() => {
    if (!isAuthenticated || !scanId) return;

    let pollTimer: ReturnType<typeof setInterval> | null = null;

    const loadScan = async () => {
      try {
        const data = await api.getScan(scanId);
        setScan(data);
        setLoading(false);

        if (data.status === "running" || data.status === "pending") {
          pollTimer = setInterval(async () => {
            try {
              const fresh = await api.getScan(scanId);
              setScan(fresh);
              if (fresh.status === "completed" || fresh.status === "failed") {
                if (pollTimer) clearInterval(pollTimer);
              }
            } catch {
              // ignore transient errors
            }
          }, 2000);
        }
      } catch {
        setLoading(false);
      }
    };

    loadScan();

    return () => {
      if (pollTimer) clearInterval(pollTimer);
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, [isAuthenticated, scanId]);

  const severityCounts = scan?.findings.reduce(
    (acc, f) => {
      const key = f.severity as keyof typeof acc;
      if (key in acc) acc[key]++;
      return acc;
    },
    { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 }
  ) || { CRITICAL: 0, HIGH: 0, MEDIUM: 0, LOW: 0 };

  const filteredFindings =
    scan?.findings.filter((f) => filter === "all" || f.severity === filter) ||
    [];

  // Detect framework from first finding
  const detectedFramework =
    scan?.findings.find((f) => f.detected_framework)?.detected_framework || null;

  const handleRescan = async () => {
    if (!scan) return;
    setRescanning(true);
    try {
      const targetUrl = scan.target_url;
      await api.deleteScan(scanId);
      const newScan = await api.createScan(targetUrl);
      router.replace(`/dashboard/scan/${newScan.id}`);
    } catch {
      setRescanning(false);
    }
  };

  const handleDownloadPdf = async () => {
    setDownloadingPdf(true);
    try {
      await api.downloadReport(scanId);
    } catch (err) {
      if (err instanceof ApiError) {
        alert(err.detail);
      }
    } finally {
      setDownloadingPdf(false);
    }
  };

  const handleUpgrade = async () => {
    try {
      const { checkout_url } = await api.createCheckout();
      window.location.href = checkout_url;
    } catch {
      // ignore
    }
  };

  if (authLoading || loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-text-muted">Loading scan...</div>
      </div>
    );
  }

  if (!scan) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-text-muted">Scan not found.</div>
      </div>
    );
  }

  const isRunning = scan.status === "running" || scan.status === "pending";

  return (
    <>
      <Navbar />
      <main className="max-w-6xl mx-auto px-6 py-8">
        {/* Header */}
        <div className="flex items-center justify-between mb-6">
          <div className="flex items-center gap-3 min-w-0">
            <Link
              href="/dashboard"
              className="text-text-muted hover:text-text transition-colors shrink-0"
            >
              &larr; Back
            </Link>
            <h1 className="text-xl font-bold truncate">{scan.target_url}</h1>
            {detectedFramework && (
              <span className="shrink-0 text-xs font-medium px-2.5 py-1 rounded-full bg-white/[0.06] border border-white/[0.1] text-text-muted">
                {FRAMEWORK_LABELS[detectedFramework] || detectedFramework}
              </span>
            )}
          </div>
          <div className="flex items-center gap-2">
            {!isRunning && scan.status === "completed" && isPro && (
              <button
                onClick={handleDownloadPdf}
                disabled={downloadingPdf}
                className="shrink-0 inline-flex items-center gap-2 px-4 py-2 border border-white/[0.12] hover:border-white/[0.2] text-text rounded-lg transition-colors disabled:opacity-50"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
                  <polyline points="7 10 12 15 17 10" />
                  <line x1="12" y1="15" x2="12" y2="3" />
                </svg>
                {downloadingPdf ? "Downloading..." : "PDF Report"}
              </button>
            )}
            {!isRunning && scan.status === "completed" && !isPro && (
              <button
                onClick={handleUpgrade}
                className="shrink-0 inline-flex items-center gap-2 px-4 py-2 border border-green/30 text-green hover:bg-green/5 rounded-lg transition-colors text-sm"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="14"
                  height="14"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                >
                  <path d="M12 2L2 7l10 5 10-5-10-5z" />
                  <path d="M2 17l10 5 10-5" />
                  <path d="M2 12l10 5 10-5" />
                </svg>
                PDF Report (Pro)
              </button>
            )}
            {!isRunning && (
              <button
                onClick={handleRescan}
                disabled={rescanning}
                className="shrink-0 inline-flex items-center gap-2 px-4 py-2 bg-green hover:bg-green-dark text-bg font-semibold rounded-lg transition-colors disabled:opacity-50"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  width="16"
                  height="16"
                  viewBox="0 0 24 24"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="2"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                >
                  <path d="M21.5 2v6h-6M2.5 22v-6h6M2 11.5a10 10 0 0 1 18.8-4.3M22 12.5a10 10 0 0 1-18.8 4.2" />
                </svg>
                {rescanning ? "Rescanning..." : "Rescan"}
              </button>
            )}
          </div>
        </div>

        {/* Progress or Score */}
        {isRunning ? (
          <div className="mb-8 p-6 bg-bg-card border border-white/[0.06] rounded-xl">
            <p className="text-text-muted mb-3">
              Scanning... {scan.checks_completed}/{scan.checks_total} checks
            </p>
            <div className="w-full bg-white/[0.06] rounded-full h-2">
              <div
                className="bg-green h-2 rounded-full transition-all duration-500"
                style={{
                  width: `${scan.checks_total > 0 ? (scan.checks_completed / scan.checks_total) * 100 : 0}%`,
                }}
              />
            </div>
          </div>
        ) : scan.status === "failed" ? (
          <div className="mb-8 p-6 bg-severity-critical/5 border border-severity-critical/20 rounded-xl">
            <p className="text-severity-critical font-semibold">Scan Failed</p>
            <p className="text-sm text-text-muted mt-1">
              {scan.error_message || "An error occurred during scanning."}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-5 gap-6 mb-8">
            {/* Score */}
            <div className="md:col-span-1 flex justify-center">
              <ScoreRing score={scan.score || 0} />
            </div>

            {/* Severity Summary */}
            <div className="md:col-span-4 grid grid-cols-4 gap-3">
              {(["CRITICAL", "HIGH", "MEDIUM", "LOW"] as const).map((sev) => (
                <button
                  key={sev}
                  onClick={() =>
                    setFilter(filter === sev ? "all" : sev)
                  }
                  className={`p-4 rounded-lg border transition-colors ${
                    filter === sev
                      ? "border-white/20 bg-white/[0.04]"
                      : "border-white/[0.06] bg-bg-card hover:border-white/[0.12]"
                  }`}
                >
                  <p className="text-2xl font-bold">{severityCounts[sev]}</p>
                  <p
                    className={`text-sm text-severity-${sev.toLowerCase()}`}
                  >
                    {sev}
                  </p>
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Findings */}
        {!isRunning && scan.status !== "failed" && (
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Finding List */}
            <div className="lg:col-span-1 space-y-2">
              <h2 className="text-lg font-semibold mb-3">
                Findings ({filteredFindings.length})
              </h2>
              {filteredFindings.length === 0 ? (
                <p className="text-text-muted text-sm">
                  {filter === "all"
                    ? "No findings detected."
                    : "No findings for this severity."}
                </p>
              ) : (
                filteredFindings.map((f) => (
                  <button
                    key={f.id}
                    onClick={() => setSelectedFinding(f)}
                    className={`w-full text-left p-3 rounded-lg border transition-colors ${
                      selectedFinding?.id === f.id
                        ? "border-green/50 bg-green/5"
                        : "border-white/[0.06] bg-bg-card hover:border-white/[0.12]"
                    }`}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <p className="text-sm font-medium leading-tight">
                        {f.title}
                      </p>
                      <SeverityBadge severity={f.severity as Severity} />
                    </div>
                    <p className="text-xs text-text-muted mt-1">{f.category}</p>
                  </button>
                ))
              )}
            </div>

            {/* Finding Detail */}
            <div className="lg:col-span-2">
              {selectedFinding ? (
                <div className="p-6 bg-bg-card border border-white/[0.06] rounded-xl">
                  <div className="flex items-start justify-between mb-4">
                    <h3 className="text-lg font-semibold">
                      {selectedFinding.title}
                    </h3>
                    <SeverityBadge
                      severity={selectedFinding.severity as Severity}
                    />
                  </div>

                  <div className="space-y-4 text-sm">
                    <div>
                      <p className="text-text-muted mb-1">Description</p>
                      <p>{selectedFinding.description}</p>
                    </div>

                    {/* Risk Explanation (free for all) */}
                    {selectedFinding.risk_explanation && (
                      <div className="p-4 bg-severity-medium/5 border border-severity-medium/20 rounded-lg">
                        <div className="flex items-center gap-2 mb-2">
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            width="16"
                            height="16"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            className="text-severity-medium"
                          >
                            <circle cx="12" cy="12" r="10" />
                            <line x1="12" y1="8" x2="12" y2="12" />
                            <line x1="12" y1="16" x2="12.01" y2="16" />
                          </svg>
                          <p className="font-semibold text-severity-medium">
                            What This Means
                          </p>
                        </div>
                        <p className="text-text/80">
                          {selectedFinding.risk_explanation}
                        </p>
                      </div>
                    )}

                    {selectedFinding.location && (
                      <div>
                        <p className="text-text-muted mb-1">Location</p>
                        <p className="font-mono text-xs bg-white/[0.03] p-2 rounded">
                          {selectedFinding.location}
                        </p>
                      </div>
                    )}

                    {/* Framework-specific Fix (Pro only) */}
                    {selectedFinding.framework_fix ? (
                      <div className="p-4 bg-green/5 border border-green/20 rounded-lg">
                        <div className="flex items-center gap-2 mb-2">
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            width="16"
                            height="16"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            className="text-green"
                          >
                            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                          </svg>
                          <p className="font-semibold text-green">
                            Fix for{" "}
                            {detectedFramework
                              ? FRAMEWORK_LABELS[detectedFramework] ||
                                detectedFramework
                              : "your framework"}
                          </p>
                        </div>
                        <pre className="font-mono text-xs bg-black/30 p-3 rounded overflow-x-auto whitespace-pre-wrap text-green/90">
                          {selectedFinding.framework_fix}
                        </pre>
                      </div>
                    ) : !isPro && selectedFinding.fix === null ? (
                      <div className="p-4 bg-white/[0.02] border border-white/[0.08] rounded-lg relative overflow-hidden">
                        <div className="absolute inset-0 backdrop-blur-[2px]" />
                        <div className="relative z-10 text-center py-4">
                          <svg
                            xmlns="http://www.w3.org/2000/svg"
                            width="24"
                            height="24"
                            viewBox="0 0 24 24"
                            fill="none"
                            stroke="currentColor"
                            strokeWidth="2"
                            strokeLinecap="round"
                            strokeLinejoin="round"
                            className="mx-auto text-text-muted mb-2"
                          >
                            <rect
                              x="3"
                              y="11"
                              width="18"
                              height="11"
                              rx="2"
                              ry="2"
                            />
                            <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                          </svg>
                          <p className="font-semibold mb-1">
                            Fix code locked
                          </p>
                          <p className="text-text-muted text-xs mb-3">
                            Get framework-specific fix code with exact
                            file and code to copy-paste
                          </p>
                          <button
                            onClick={handleUpgrade}
                            className="px-4 py-2 bg-green hover:bg-green-dark text-bg font-semibold rounded-lg transition-colors text-sm"
                          >
                            Unlock with Pro — $49
                          </button>
                        </div>
                      </div>
                    ) : null}

                    {/* Generic fix (shown for pro users when no framework fix) */}
                    {selectedFinding.fix &&
                      !selectedFinding.framework_fix && (
                        <div className="p-4 bg-green/5 border border-green/20 rounded-lg">
                          <div className="flex items-center gap-2 mb-2">
                            <svg
                              xmlns="http://www.w3.org/2000/svg"
                              width="16"
                              height="16"
                              viewBox="0 0 24 24"
                              fill="none"
                              stroke="currentColor"
                              strokeWidth="2"
                              strokeLinecap="round"
                              strokeLinejoin="round"
                              className="text-green"
                            >
                              <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                            </svg>
                            <p className="font-semibold text-green">
                              How to Mitigate
                            </p>
                          </div>
                          <p className="text-green/90">
                            {selectedFinding.fix}
                          </p>
                        </div>
                      )}

                    <div className="flex flex-wrap gap-3 text-xs">
                      {selectedFinding.cwe && (
                        <span className="px-2 py-1 bg-white/[0.04] border border-white/[0.08] rounded">
                          {selectedFinding.cwe}
                        </span>
                      )}
                      {selectedFinding.owasp && (
                        <span className="px-2 py-1 bg-white/[0.04] border border-white/[0.08] rounded">
                          {selectedFinding.owasp}
                        </span>
                      )}
                      <span className="px-2 py-1 bg-white/[0.04] border border-white/[0.08] rounded">
                        {selectedFinding.category}
                      </span>
                    </div>

                    {/* Raw Evidence (Pro only) */}
                    {selectedFinding.raw_evidence ? (
                      <div>
                        <p className="text-text-muted mb-1">Evidence</p>
                        <pre className="font-mono text-xs bg-white/[0.03] p-3 rounded overflow-x-auto max-h-40">
                          {selectedFinding.raw_evidence}
                        </pre>
                      </div>
                    ) : !isPro ? (
                      <div className="text-xs text-text-muted/60 flex items-center gap-1">
                        <svg
                          xmlns="http://www.w3.org/2000/svg"
                          width="12"
                          height="12"
                          viewBox="0 0 24 24"
                          fill="none"
                          stroke="currentColor"
                          strokeWidth="2"
                        >
                          <rect
                            x="3"
                            y="11"
                            width="18"
                            height="11"
                            rx="2"
                            ry="2"
                          />
                          <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                        </svg>
                        Raw evidence available with Pro
                      </div>
                    ) : null}
                  </div>
                </div>
              ) : (
                <div className="flex items-center justify-center h-64 text-text-muted">
                  Select a finding to view details
                </div>
              )}
            </div>
          </div>
        )}
      </main>
    </>
  );
}
