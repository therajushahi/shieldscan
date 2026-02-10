"use client";

import { useState } from "react";
import { useAuth } from "@/lib/auth-context";
import { api, ApiError } from "@/lib/api";

const features = [
  { name: "Scans per month", free: "3", pro: "Unlimited" },
  { name: "Security score + severity breakdown", free: true, pro: true },
  { name: "Finding titles + descriptions", free: true, pro: true },
  { name: "Plain English risk explanations", free: true, pro: true },
  { name: "CWE/OWASP references", free: true, pro: true },
  { name: "Framework detection", free: true, pro: true },
  { name: "Framework-specific fix code", free: false, pro: true },
  { name: "Raw evidence", free: false, pro: true },
  { name: "PDF report export", free: false, pro: true },
];

function CheckIcon() {
  return (
    <svg
      className="w-5 h-5 text-green flex-shrink-0"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
      strokeWidth={2}
    >
      <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
    </svg>
  );
}

function XIcon() {
  return (
    <svg
      className="w-5 h-5 text-text-muted/40 flex-shrink-0"
      fill="none"
      viewBox="0 0 24 24"
      stroke="currentColor"
      strokeWidth={2}
    >
      <path
        strokeLinecap="round"
        strokeLinejoin="round"
        d="M6 18L18 6M6 6l12 12"
      />
    </svg>
  );
}

export default function Pricing() {
  const { user, isAuthenticated } = useAuth();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleUpgrade = async () => {
    if (!isAuthenticated) {
      window.location.href = "/login";
      return;
    }

    setLoading(true);
    setError("");
    try {
      const { checkout_url } = await api.createCheckout();
      window.location.href = checkout_url;
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.detail);
      } else {
        setError("Failed to start checkout. Please try again.");
      }
      setLoading(false);
    }
  };

  const isPro = user?.tier === "pro";

  return (
    <section id="pricing" className="px-6 py-20">
      <h2 className="text-2xl font-bold text-white text-center mb-2">
        Simple pricing. No subscriptions.
      </h2>
      <p className="text-text-muted text-center mb-12">
        Start free. Upgrade when you need framework-specific fixes and reports.
      </p>

      <div className="grid md:grid-cols-2 gap-6 max-w-3xl mx-auto">
        {/* Free Tier */}
        <div className="p-6 rounded-xl border border-white/[0.06] bg-bg-card">
          <h3 className="text-xl font-bold mb-1">Free</h3>
          <p className="text-text-muted text-sm mb-4">
            Get started with basic scanning
          </p>
          <p className="text-3xl font-bold mb-6">
            $0
            <span className="text-sm text-text-muted font-normal"> forever</span>
          </p>

          <ul className="space-y-3 mb-6">
            {features.map((f) => (
              <li key={f.name} className="flex items-center gap-3 text-sm">
                {f.free === true ||
                (typeof f.free === "string" && f.free !== "false") ? (
                  <CheckIcon />
                ) : (
                  <XIcon />
                )}
                <span className={f.free ? "" : "text-text-muted/60"}>
                  {f.name}
                  {typeof f.free === "string" && (
                    <span className="text-text-muted ml-1">({f.free})</span>
                  )}
                </span>
              </li>
            ))}
          </ul>

          <button
            disabled
            className="w-full py-3 rounded-lg border border-white/[0.12] text-text-muted font-medium cursor-default"
          >
            Current Plan
          </button>
        </div>

        {/* Pro Tier */}
        <div className="p-6 rounded-xl border-2 border-green/40 bg-bg-card relative">
          <div className="absolute -top-3 left-6 px-3 py-0.5 bg-green text-bg text-xs font-bold rounded-full">
            RECOMMENDED
          </div>
          <h3 className="text-xl font-bold mb-1">Pro</h3>
          <p className="text-text-muted text-sm mb-4">
            Framework-specific fixes, PDF reports, unlimited scans
          </p>
          <p className="text-3xl font-bold mb-6">
            $49
            <span className="text-sm text-text-muted font-normal">
              {" "}
              one-time
            </span>
          </p>

          <ul className="space-y-3 mb-6">
            {features.map((f) => (
              <li key={f.name} className="flex items-center gap-3 text-sm">
                <CheckIcon />
                <span>
                  {f.name}
                  {typeof f.pro === "string" && (
                    <span className="text-text-muted ml-1">({f.pro})</span>
                  )}
                </span>
              </li>
            ))}
          </ul>

          {isPro ? (
            <button
              disabled
              className="w-full py-3 rounded-lg bg-green/20 text-green font-semibold cursor-default"
            >
              Active
            </button>
          ) : (
            <button
              onClick={handleUpgrade}
              disabled={loading}
              className="w-full py-3 rounded-lg bg-green hover:bg-green-dark text-bg font-semibold transition-colors disabled:opacity-50"
            >
              {loading ? "Redirecting..." : "Upgrade to Pro — $49"}
            </button>
          )}

          {error && (
            <p className="mt-2 text-sm text-severity-critical text-center">
              {error}
            </p>
          )}
        </div>
      </div>
    </section>
  );
}
