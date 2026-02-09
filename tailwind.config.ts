import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        bg: "#0C0E11",
        "bg-card": "rgba(255,255,255,0.02)",
        text: "#E0E0E0",
        "text-muted": "#888888",
        green: {
          DEFAULT: "#63D297",
          dark: "#43B86D",
          darkest: "#3BA55D",
        },
        severity: {
          critical: "#FF3B30",
          high: "#FF9500",
          medium: "#FFD60A",
          low: "#30D158",
        },
        border: "rgba(255,255,255,0.06)",
      },
      fontFamily: {
        sans: ["var(--font-dm-sans)", "system-ui", "sans-serif"],
        mono: ["var(--font-jetbrains-mono)", "monospace"],
      },
      keyframes: {
        "fade-slide-in": {
          "0%": { opacity: "0", transform: "translateY(16px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "scan-line": {
          "0%": { width: "0%" },
          "100%": { width: "100%" },
        },
      },
      animation: {
        "fade-in": "fade-slide-in 0.5s ease-out forwards",
        "scan-line": "scan-line 2.5s ease-out forwards",
      },
    },
  },
  plugins: [],
};
export default config;
