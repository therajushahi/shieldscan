"use client";

import { useState, useEffect } from "react";
import { useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import { useAuth } from "@/lib/auth-context";
import { api, ScanResponse, ApiError } from "@/lib/api";
import Navbar from "@/components/Navbar";

export default function DashboardPage() {
  const { isAuthenticated, isLoading, user, billingStatus, logout, refreshBilling } =
    useAuth();
  const [scans, setScans] = useState<ScanResponse[]>([]);
  const [targetUrl, setTargetUrl] = useState("");
  const [scanning, setScanning] = useState(false);
  const [error, setError] = useState("");
  const [paymentSuccess, setPaymentSuccess] = useState(false);
  const router = useRouter();
  const searchParams = useSearchParams();

  useEffect(() => {
    if (!isLoading && !isAuthenticated) {
      router.push("/login");
    }
  }, [isAuthenticated, isLoading, router]);

  useEffect(() => {
    if (isAuthenticated) {
      loadScans();
    }
  }, [isAuthenticated]);

  // Handle payment success redirect
  useEffect(() => {
    if (searchParams.get("payment") === "success") {
      setPaymentSuccess(true);
      refreshBilling();
      // Clean URL
      const url = new URL(window.location.href);
      url.searchParams.delete("payment");
      window.history.replaceState({}, "", url.toString());
    }
  }, [searchParams, refreshBilling]);

  const loadScans = async () => {
    try {
      const data = await api.listScans();
      setScans(data);
    } catch {
      // ignore
    }
  };

  const handleScan = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setScanning(true);

    try {
      const scan = await api.createScan(targetUrl);
      setTargetUrl("");
      router.push(`/dashboard/scan/${scan.id}`);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.detail);
      } else {
        setError("Failed to start scan.");
      }
      setScanning(false);
    }
  };

  const handleUpgrade = async () => {
    try {
      const { checkout_url } = await api.createCheckout();
      window.location.href = checkout_url;
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.detail);
      }
    }
  };

  const statusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "text-green";
      case "running":
        return "text-severity-medium";
      case "failed":
        return "text-severity-critical";
      default:
        return "text-text-muted";
    }
  };

  const scoreColor = (score: number | null) => {
    if (score === null) return "";
    if (score >= 80) return "text-green";
    if (score >= 50) return "text-severity-medium";
    return "text-severity-critical";
  };

  const handleDelete = async (e: React.MouseEvent, scanId: string) => {
    e.preventDefault();
    e.stopPropagation();
    if (!confirm("Delete this scan and all its findings?")) return;
    try {
      await api.deleteScan(scanId);
      setScans((prev) => prev.filter((s) => s.id !== scanId));
    } catch {
      setError("Failed to delete scan.");
    }
  };

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-text-muted">Loading...</div>
      </div>
    );
  }

  const isPro = user?.is_pro || false;
  const scansUsed = billingStatus?.scans_used ?? 0;
  const scansLimit = billingStatus?.scans_limit ?? 3;
  const canScan = billingStatus?.can_scan ?? true;

  return (
    <>
      <Navbar />
      <main className="max-w-5xl mx-auto px-6 py-8">
        <div className="flex items-center justify-between mb-8">
          <h1 className="text-2xl font-bold">Dashboard</h1>
          <button
            onClick={logout}
            className="text-sm text-text-muted hover:text-text transition-colors"
          >
            Sign out
          </button>
        </div>

        {/* Payment Success Banner */}
        {paymentSuccess && (
          <div className="mb-6 p-4 bg-green/10 border border-green/30 rounded-lg flex items-center gap-3">
            <svg
              className="w-6 h-6 text-green flex-shrink-0"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={2}
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
              />
            </svg>
            <div>
              <p className="font-semibold text-green">Welcome to Pro!</p>
              <p className="text-sm text-text-muted">
                You now have unlimited scans, framework-specific fixes, and PDF
                reports.
              </p>
            </div>
            <button
              onClick={() => setPaymentSuccess(false)}
              className="ml-auto text-text-muted hover:text-text"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>
        )}

        {/* Quota Bar (free users only) */}
        {!isPro && (
          <div className="mb-6 p-4 bg-bg-card border border-white/[0.06] rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-text-muted">
                {scansUsed} of {scansLimit} free scans used this month
              </span>
              <button
                onClick={handleUpgrade}
                className="text-sm font-medium text-green hover:text-green-dark transition-colors"
              >
                Upgrade to Pro
              </button>
            </div>
            <div className="w-full bg-white/[0.06] rounded-full h-2">
              <div
                className="bg-green h-2 rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min((scansUsed / scansLimit) * 100, 100)}%`,
                }}
              />
            </div>
          </div>
        )}

        {/* New Scan Form */}
        <form onSubmit={handleScan} className="mb-8">
          <div className="flex gap-3">
            <input
              type="url"
              required
              value={targetUrl}
              onChange={(e) => setTargetUrl(e.target.value)}
              placeholder="https://example.com"
              className="flex-1 px-4 py-3 bg-bg-card border border-white/[0.06] rounded-lg text-text focus:outline-none focus:border-green/50"
            />
            <button
              type="submit"
              disabled={scanning || !canScan}
              className="px-6 py-3 bg-green hover:bg-green-dark text-bg font-semibold rounded-lg transition-colors disabled:opacity-50"
            >
              {scanning ? "Starting..." : !canScan ? "Limit Reached" : "Scan"}
            </button>
          </div>
          {error && (
            <p className="mt-2 text-sm text-severity-critical">{error}</p>
          )}
          {!canScan && !isPro && (
            <p className="mt-2 text-sm text-severity-medium">
              You&apos;ve used all {scansLimit} free scans this month.{" "}
              <button
                onClick={handleUpgrade}
                className="text-green hover:underline font-medium"
              >
                Upgrade to Pro for unlimited scans
              </button>
            </p>
          )}
        </form>

        {/* Scan History */}
        <h2 className="text-lg font-semibold mb-4">Scan History</h2>

        {scans.length === 0 ? (
          <div className="text-center py-12 text-text-muted">
            <p>No scans yet. Enter a URL above to run your first scan.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {scans.map((scan) => (
              <Link
                key={scan.id}
                href={`/dashboard/scan/${scan.id}`}
                className="block p-4 bg-bg-card border border-white/[0.06] rounded-lg hover:border-white/[0.12] transition-colors"
              >
                <div className="flex items-center justify-between">
                  <div>
                    <p className="font-medium truncate max-w-md">
                      {scan.target_url}
                    </p>
                    <p className="text-sm text-text-muted mt-1">
                      {new Date(scan.created_at).toLocaleDateString()} &middot;{" "}
                      <span className={statusColor(scan.status)}>
                        {scan.status}
                      </span>
                    </p>
                  </div>
                  <div className="flex items-center gap-4">
                    <div className="text-right">
                      {scan.score !== null && (
                        <p
                          className={`text-2xl font-bold ${scoreColor(scan.score)}`}
                        >
                          {scan.score}
                        </p>
                      )}
                      {scan.status === "running" && (
                        <p className="text-sm text-text-muted">
                          {scan.checks_completed}/{scan.checks_total} checks
                        </p>
                      )}
                    </div>
                    <button
                      onClick={(e) => handleDelete(e, scan.id)}
                      title="Delete scan"
                      className="p-2 text-text-muted hover:text-severity-critical transition-colors rounded-lg hover:bg-white/[0.06]"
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
                        <polyline points="3 6 5 6 21 6" />
                        <path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2" />
                        <line x1="10" y1="11" x2="10" y2="17" />
                        <line x1="14" y1="11" x2="14" y2="17" />
                      </svg>
                    </button>
                  </div>
                </div>
              </Link>
            ))}
          </div>
        )}
      </main>
    </>
  );
}
