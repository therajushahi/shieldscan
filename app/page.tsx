import Navbar from "@/components/Navbar";
import Hero from "@/components/Hero";
import TerminalPreview from "@/components/TerminalPreview";
import Features from "@/components/Features";
import Pricing from "@/components/Pricing";

export default function Home() {
  return (
    <>
      <Navbar />
      <main>
        <Hero />
        <TerminalPreview />
        <Features />
        <Pricing />
        <footer className="border-t border-white/[0.06] py-8 px-6 text-center">
          <p className="text-sm text-text-muted">
            &copy; {new Date().getFullYear()} ShieldScan. Built for security
            teams.
          </p>
        </footer>
      </main>
    </>
  );
}
