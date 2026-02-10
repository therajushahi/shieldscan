import Link from "next/link";

export default function Hero() {
  return (
    <section className="pt-32 pb-16 px-6">
      <div className="max-w-4xl mx-auto text-center">
        <div className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full bg-white/[0.04] border border-white/[0.06] mb-8 animate-fade-in">
          <div className="w-1.5 h-1.5 rounded-full bg-green" />
          <span className="text-xs text-text-muted">
            Trusted by 800+ security teams
          </span>
        </div>

        <h1 className="text-4xl sm:text-5xl md:text-6xl font-bold text-white leading-tight mb-6 animate-fade-in delay-1">
          Find vulnerabilities
          <br />
          <span className="text-green">before attackers do</span>
        </h1>

        <p className="text-lg text-text-muted max-w-2xl mx-auto mb-10 animate-fade-in delay-2">
          Scan any web application for 35+ common vulnerabilities across OWASP
          Top 10 categories. Simple UI. Actionable fixes. No recurring fees.
        </p>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-4 animate-fade-in delay-3">
          <a
            href="#pricing"
            className="px-8 py-3 rounded-lg bg-green hover:bg-green-dark text-bg font-semibold transition-colors text-base"
          >
            Buy $49{" "}
            <span className="line-through opacity-60 text-sm ml-1">$79</span>
          </a>
          <Link
            href="/demo"
            className="px-8 py-3 rounded-lg border border-white/[0.1] text-white hover:bg-white/[0.04] transition-colors text-base"
          >
            Live Demo
          </Link>
        </div>
      </div>
    </section>
  );
}
