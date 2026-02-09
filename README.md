# ShieldScan

Web vulnerability scanner with a marketing landing page and interactive demo. Dark theme, green accents, clean minimal UI.

![ShieldScan Screenshot](public/og-image.png)

## Features

- 35+ vulnerability checks across OWASP Top 10 categories
- Interactive scanner demo with simulated results
- Severity filtering and category-based grouping
- Detailed finding view with OWASP mapping and remediation guidance
- Responsive dark theme with animated terminal preview

## Tech Stack

- **Framework**: Next.js 14 (App Router)
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Fonts**: DM Sans + JetBrains Mono (Google Fonts via next/font)

## Getting Started

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build

# Start production server
npm start
```

Open [http://localhost:3000](http://localhost:3000) for the landing page.
Open [http://localhost:3000/demo](http://localhost:3000/demo) for the interactive scanner demo.

## Project Structure

```
shieldscan/
├── app/
│   ├── layout.tsx          # Root layout with fonts and meta
│   ├── page.tsx            # Landing page
│   ├── demo/page.tsx       # Interactive scanner demo
│   └── globals.css         # Tailwind + custom styles
├── components/             # UI components
│   ├── Navbar.tsx
│   ├── Hero.tsx
│   ├── TerminalPreview.tsx
│   ├── Features.tsx
│   ├── Pricing.tsx
│   ├── ScanInput.tsx
│   ├── ScanProgress.tsx
│   ├── ScoreRing.tsx
│   ├── VulnCard.tsx
│   ├── VulnDetail.tsx
│   ├── SeverityBadge.tsx
│   ├── FilterBar.tsx
│   └── HiddenFindings.tsx
├── lib/
│   ├── vulnerabilities.ts  # 35 vulnerability definitions
│   ├── hidden-findings.ts  # 15 locked/advanced findings
│   └── types.ts            # TypeScript interfaces
└── public/
    └── og-image.png        # Open Graph image placeholder
```

## License

MIT
