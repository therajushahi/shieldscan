const checks = [
  "35+ vulnerability checks",
  "OWASP Top 10 coverage",
  "Actionable fix recommendations",
  "Clean exportable reports",
  "Runs locally — no data leaves your machine",
  "Unlimited scans",
  "Lifetime updates",
  "Priority email support",
];

export default function Pricing() {
  return (
    <section id="pricing" className="px-6 py-20">
      <div className="max-w-md mx-auto">
        <h2 className="text-2xl font-bold text-white text-center mb-12">
          Simple pricing. No subscriptions.
        </h2>
        <div className="rounded-xl border border-green/30 bg-bg-card p-8 text-center animate-fade-in">
          <div className="text-sm text-text-muted mb-2 uppercase tracking-wider">
            Lifetime License
          </div>
          <div className="flex items-baseline justify-center gap-2 mb-1">
            <span className="text-5xl font-bold text-white">$49</span>
            <span className="text-lg text-text-muted line-through">$79</span>
          </div>
          <div className="text-sm text-text-muted mb-8">
            One-time payment. Forever yours.
          </div>

          <ul className="text-left space-y-3 mb-8">
            {checks.map((c) => (
              <li key={c} className="flex items-start gap-3 text-sm">
                <svg
                  className="w-5 h-5 text-green flex-shrink-0 mt-0.5"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  strokeWidth={2}
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    d="M5 13l4 4L19 7"
                  />
                </svg>
                <span className="text-text">{c}</span>
              </li>
            ))}
          </ul>

          <button className="w-full py-3 rounded-lg bg-green hover:bg-green-dark text-bg font-semibold transition-colors text-base">
            Get ShieldScan
          </button>
        </div>
      </div>
    </section>
  );
}
