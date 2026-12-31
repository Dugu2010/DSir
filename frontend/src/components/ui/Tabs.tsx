'use client';

import { cn } from '@/lib/utils';

interface TabsProps {
  tabs: { id: string; label: string; count?: number }[];
  activeTab: string;
  onChange: (id: string) => void;
  className?: string;
}

export function Tabs({ tabs, activeTab, onChange, className }: TabsProps) {
  return (
    <div className={cn('flex gap-1 overflow-x-auto border-b border-border', className)} role="tablist">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          type="button"
          role="tab"
          aria-selected={activeTab === tab.id}
          onClick={() => onChange(tab.id)}
          className={cn(
            'relative whitespace-nowrap px-3.5 py-2.5 text-sm font-medium transition-colors',
            activeTab === tab.id
              ? 'text-ink'
              : 'text-ink-secondary hover:text-ink',
          )}
        >
          {tab.label}
          {tab.count !== undefined && (
            <span
              className={cn(
                'ml-1.5 rounded-full px-1.5 py-0.5 text-xs tabular-nums',
                activeTab === tab.id
                  ? 'bg-coral-500/12 text-coral-700 dark:text-coral-400'
                  : 'bg-surface-tertiary text-ink-tertiary',
              )}
            >
              {tab.count}
            </span>
          )}
          {activeTab === tab.id && (
            <span className="absolute inset-x-3 -bottom-px h-0.5 rounded-full bg-coral-500" aria-hidden="true" />
          )}
        </button>
      ))}
    </div>
  );
}

interface SegmentedProps {
  options: { value: string; label: string; count?: number }[];
  value: string;
  onChange: (value: string) => void;
  ariaLabel?: string;
  className?: string;
}

/** Pill-style filter group. Scrolls sideways on small screens. */
export function Segmented({ options, value, onChange, ariaLabel, className }: SegmentedProps) {
  return (
    <div
      role="group"
      aria-label={ariaLabel}
      className={cn('flex min-w-0 max-w-full gap-1.5 overflow-x-auto py-1 scrollbar-thin', className)}
    >
      {options.map((option) => {
        const active = option.value === value;
        return (
          <button
            key={option.value || 'all'}
            type="button"
            aria-pressed={active}
            onClick={() => onChange(option.value)}
            className={cn(
              'inline-flex flex-shrink-0 items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[13px] font-medium transition-colors',
              active
                ? 'bg-coral-500 text-on-coral'
                : 'bg-surface text-ink-secondary ring-1 ring-inset ring-border hover:bg-surface-tertiary hover:text-ink',
            )}
          >
            {option.label}
            {option.count !== undefined && (
              <span className={cn('text-[11px] tabular-nums', active ? 'text-on-coral' : 'text-ink-tertiary')}>
                {option.count}
              </span>
            )}
          </button>
        );
      })}
    </div>
  );
}
