"use client";

interface ScanProgressProps {
  progress: number;
}

export default function ScanProgress({ progress }: ScanProgressProps) {
  return (
    <div className="space-y-3 animate-fade-in">
      <div className="flex items-center justify-between text-sm">
        <span className="text-text-muted font-mono">Scanning target...</span>
        <span className="text-green font-mono">{Math.round(progress)}%</span>
      </div>
      <div className="h-1.5 bg-white/[0.04] rounded-full overflow-hidden">
        <div
          className="h-full bg-green rounded-full transition-all duration-150 ease-out"
          style={{ width: `${progress}%` }}
        />
      </div>
      <div className="text-xs text-text-muted/60 font-mono">
        {progress < 20 && "Resolving target..."}
        {progress >= 20 && progress < 40 && "Testing injection vectors..."}
        {progress >= 40 && progress < 60 && "Checking authentication..."}
        {progress >= 60 && progress < 80 && "Analyzing configurations..."}
        {progress >= 80 && progress < 95 && "Scanning headers & TLS..."}
        {progress >= 95 && "Finalizing report..."}
      </div>
    </div>
  );
}
