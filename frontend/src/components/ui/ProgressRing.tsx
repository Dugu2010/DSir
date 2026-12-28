import { cn } from "@/lib/utils";

interface ProgressRingProps {
  /** 0–100 */
  value: number;
  size?: number;
  stroke?: number;
  label?: React.ReactNode;
  sublabel?: React.ReactNode;
  className?: string;
  /** Screen-reader label for the ring. */
  ariaLabel?: string;
}

/** Small circular progress indicator. Fills from the top, clockwise. */
export function ProgressRing({
  value,
  size = 76,
  stroke = 6,
  label,
  sublabel,
  className,
  ariaLabel,
}: ProgressRingProps) {
  const pct = Math.max(0, Math.min(100, Math.round(value)));
  const radius = (size - stroke) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (pct / 100) * circumference;

  return (
    <div
      className={cn("relative inline-flex flex-shrink-0 items-center justify-center", className)}
      role="img"
      aria-label={ariaLabel ?? `${pct}% complete`}
    >
      <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          strokeWidth={stroke}
          className="stroke-surface-tertiary"
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          strokeWidth={stroke}
          strokeLinecap="round"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          className="stroke-coral-500 transition-[stroke-dashoffset] duration-700 ease-out"
        />
      </svg>
      <div className="absolute inset-0 flex flex-col items-center justify-center text-center">
        {label !== undefined && (
          <span className="font-display text-lg font-medium leading-none text-ink tabular-nums">{label}</span>
        )}
        {sublabel !== undefined && (
          <span className="mt-0.5 text-[10px] font-medium uppercase tracking-wide text-ink-tertiary">{sublabel}</span>
        )}
      </div>
    </div>
  );
}
