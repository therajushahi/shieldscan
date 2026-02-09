"use client";

interface ScanInputProps {
  url: string;
  setUrl: (url: string) => void;
  onScan: () => void;
  isScanning: boolean;
}

export default function ScanInput({
  url,
  setUrl,
  onScan,
  isScanning,
}: ScanInputProps) {
  return (
    <div className="flex gap-3">
      <input
        type="text"
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        onKeyDown={(e) => e.key === "Enter" && !isScanning && onScan()}
        placeholder="https://example.com"
        disabled={isScanning}
        className="flex-1 px-4 py-3 rounded-lg bg-white/[0.03] border border-white/[0.06] text-white font-mono text-sm placeholder:text-text-muted/50 focus:outline-none focus:border-green/40 focus:ring-1 focus:ring-green/20 disabled:opacity-50 transition-colors"
      />
      <button
        onClick={onScan}
        disabled={isScanning || !url.trim()}
        className="px-6 py-3 rounded-lg bg-green hover:bg-green-dark text-bg font-semibold text-sm transition-colors disabled:opacity-50 disabled:cursor-not-allowed whitespace-nowrap"
      >
        {isScanning ? "Scanning..." : "Scan \u2192"}
      </button>
    </div>
  );
}
