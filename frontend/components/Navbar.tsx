"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth-context";

export default function Navbar() {
  const { isAuthenticated, user } = useAuth();

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 border-b border-white/[0.06] bg-bg/80 backdrop-blur-md">
      <div className="max-w-6xl mx-auto px-6 h-16 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-3">
          <div className="w-8 h-8 rounded-lg bg-green flex items-center justify-center">
            <span className="text-bg font-bold text-sm">S</span>
          </div>
          <span className="font-semibold text-white text-lg">ShieldScan</span>
          <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/[0.06] text-text-muted">
            v1.0
          </span>
        </Link>

        <div className="flex items-center gap-8">
          <a
            href="#features"
            className="text-sm text-text-muted hover:text-white transition-colors hidden sm:block"
          >
            Features
          </a>
          <a
            href="#pricing"
            className="text-sm text-text-muted hover:text-white transition-colors hidden sm:block"
          >
            Pricing
          </a>
          <Link
            href="/demo"
            className="text-sm text-text-muted hover:text-white transition-colors hidden sm:block"
          >
            Demo
          </Link>
          {isAuthenticated ? (
            <div className="flex items-center gap-3">
              {user?.is_pro && (
                <span className="text-xs font-bold px-2 py-0.5 rounded bg-green/20 text-green border border-green/30">
                  PRO
                </span>
              )}
              <Link
                href="/dashboard"
                className="text-sm font-medium px-4 py-2 rounded-lg bg-green hover:bg-green-dark text-bg transition-colors"
              >
                Dashboard
              </Link>
            </div>
          ) : (
            <Link
              href="/login"
              className="text-sm font-medium px-4 py-2 rounded-lg bg-green hover:bg-green-dark text-bg transition-colors"
            >
              Sign In
            </Link>
          )}
        </div>
      </div>
    </nav>
  );
}
