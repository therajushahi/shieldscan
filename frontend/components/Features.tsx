const features = [
  {
    icon: "\uD83D\uDD0D",
    title: "35+ Vuln Checks",
    desc: "Covers OWASP Top 10, injection flaws, misconfigurations, cryptographic failures, and more.",
  },
  {
    icon: "\u26A1",
    title: "Zero Config",
    desc: "Enter a URL and scan. No complex setup, no agents to install, no infrastructure to manage.",
  },
  {
    icon: "\uD83D\uDEE0\uFE0F",
    title: "Actionable Fixes",
    desc: "Every finding includes a clear remediation guide with code examples and best practices.",
  },
  {
    icon: "\uD83D\uDCCB",
    title: "Clean Reports",
    desc: "Export findings as structured reports. Perfect for compliance audits and stakeholder reviews.",
  },
  {
    icon: "\uD83D\uDD12",
    title: "Privacy First",
    desc: "Scans run locally. No data leaves your machine. No telemetry. No third-party tracking.",
  },
  {
    icon: "\uD83D\uDCB0",
    title: "One-time Payment",
    desc: "Pay once, use forever. No subscriptions. No per-scan fees. Lifetime updates included.",
  },
];

export default function Features() {
  return (
    <section id="features" className="px-6 py-20">
      <div className="max-w-5xl mx-auto">
        <h2 className="text-2xl font-bold text-white text-center mb-12">
          Everything you need to find vulnerabilities
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {features.map((f, i) => (
            <div
              key={f.title}
              className={`opacity-0 animate-fade-in delay-${i} p-6 rounded-xl border border-white/[0.06] bg-bg-card hover:bg-white/[0.04] transition-colors`}
            >
              <div className="text-2xl mb-3">{f.icon}</div>
              <h3 className="text-base font-semibold text-white mb-2">
                {f.title}
              </h3>
              <p className="text-sm text-text-muted leading-relaxed">
                {f.desc}
              </p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
