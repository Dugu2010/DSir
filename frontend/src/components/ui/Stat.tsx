import { cn } from "@/lib/utils";

interface StatProps {
  label: string;
  value: React.ReactNode;
  hint?: React.ReactNode;
  icon?: React.ReactNode;
  className?: string;
}

/** A single calm figure. No card unless you wrap it. */
export function Stat({ label, value, hint, icon, className }: StatProps) {
  return (
    <div className={cn("min-w-0", className)}>
      <p className="flex items-center gap-1.5 text-[11px] font-medium uppercase tracking-[0.14em] text-ink-tertiary">
        {icon && <span className="text-coral-700 dark:text-coral-400" aria-hidden="true">{icon}</span>}
        {label}
      </p>
      <p className="mt-1.5 font-display text-2xl font-medium leading-none text-ink tabular-nums sm:text-[1.75rem]">
        {value}
      </p>
      {hint && <p className="mt-1.5 text-xs text-ink-tertiary">{hint}</p>}
    </div>
  );
}

/** A compact row of figures on one surface. */
export function StatStrip({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div
      className={cn(
        "grid grid-cols-2 gap-x-4 gap-y-5 rounded-2xl border border-border bg-surface p-5 sm:grid-cols-3 sm:p-6",
        className
      )}
    >
      {children}
    </div>
  );
}
