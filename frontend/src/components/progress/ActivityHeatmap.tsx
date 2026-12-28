"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { CalendarRange } from "lucide-react";
import { progress as progressApi } from "@/lib/api";
import { cn } from "@/lib/utils";
import type { ActivityDay, ActivityResponse } from "@/lib/types";

// Intensity scale, deliberate in both themes.
// 0 = a real day with no activity (warm paper in light, faint pane in dark).
// 1..4 = coral deepens with the number of items done that day.
const LEVEL_CLASS = [
  "bg-surface-tertiary ring-1 ring-inset ring-border dark:bg-white/[0.06] dark:ring-0",
  "bg-coral-200 dark:bg-coral-500/25",
  "bg-coral-300 dark:bg-coral-500/45",
  "bg-coral-400 dark:bg-coral-500/70",
  "bg-coral-600 dark:bg-coral-500",
];

const DAY_LABELS = ["Mon", "", "Wed", "", "Fri", "", ""];
const WEEKS = 12;

const longDate = new Intl.DateTimeFormat("en-GB", { weekday: "short", day: "numeric", month: "short", year: "numeric" });
const monthShort = new Intl.DateTimeFormat("en-GB", { month: "short" });

function parseDay(value: string): Date {
  // "YYYY-MM-DD" -> local midnight, so the label never shifts a day.
  const [y, m, d] = value.split("-").map(Number);
  return new Date(y, m - 1, d);
}

function plural(n: number, one: string, many: string) {
  return `${n} ${n === 1 ? one : many}`;
}

/** Spoken description of a day: full words, for screen readers. */
function dayLabel(day: ActivityDay): string {
  if (day.is_future) return `${longDate.format(parseDay(day.date))}: not yet`;
  const parts: string[] = [];
  if (day.lessons_completed > 0) parts.push(plural(day.lessons_completed, "lesson completed", "lessons completed"));
  if (day.practice_answered > 0) parts.push(plural(day.practice_answered, "practice answer", "practice answers"));
  if (day.quiz_attempts > 0) parts.push(plural(day.quiz_attempts, "quiz attempt", "quiz attempts"));
  if (day.minutes_studied > 0) parts.push(`${day.minutes_studied} min studied`);
  return `${day.is_today ? "Today, " : ""}${longDate.format(parseDay(day.date))}: ${parts.length ? parts.join(", ") : "No activity"}`;
}

/** Compact tooltip lines: the day's real numbers, short enough for a 208 px box. */
function tooltipRows(day: ActivityDay): { items: string; minutes: string } {
  if (day.is_future) return { items: "Not yet", minutes: "" };
  const parts: string[] = [];
  if (day.lessons_completed > 0) parts.push(`${day.lessons_completed} ${day.lessons_completed === 1 ? "lesson" : "lessons"}`);
  if (day.practice_answered > 0) parts.push(`${day.practice_answered} practice`);
  if (day.quiz_attempts > 0) parts.push(`${day.quiz_attempts} ${day.quiz_attempts === 1 ? "quiz" : "quizzes"}`);
  return {
    items: parts.length ? parts.join(" · ") : "No activity",
    minutes: day.minutes_studied > 0 ? `${day.minutes_studied} min studied` : "",
  };
}

function isActive(day: ActivityDay) {
  return day.lessons_completed + day.practice_answered + day.quiz_attempts + day.minutes_studied > 0;
}

type Tip = { index: number; x: number; y: number; below: boolean };

export function ActivityHeatmap() {
  const { data, isLoading, isError, refetch } = useQuery<ActivityResponse>({
    queryKey: ["progress-activity", WEEKS],
    // The offset is read on the client only, so server and client markup match.
    queryFn: () => progressApi.getActivity(WEEKS, -new Date().getTimezoneOffset()),
    retry: false,
  });

  const gridRef = useRef<HTMLDivElement>(null);
  const cellRefs = useRef<Array<HTMLButtonElement | null>>([]);
  const [focusIndex, setFocusIndex] = useState<number | null>(null);
  const [tip, setTip] = useState<Tip | null>(null);

  const days = data?.days ?? [];
  const lastPastIndex = useMemo(() => {
    const i = days.findIndex((d) => d.is_future);
    return i === -1 ? days.length - 1 : i - 1;
  }, [days]);
  const tabbable = focusIndex !== null && focusIndex <= lastPastIndex ? focusIndex : lastPastIndex < 0 ? null : lastPastIndex;
  const activeDays = useMemo(() => days.filter((d) => !d.is_future && isActive(d)).length, [days]);

  // Columns are Monday-to-Sunday weeks; future days are blank placeholders.
  const columns = useMemo(() => {
    const cols: ActivityDay[][] = [];
    for (let w = 0; w < WEEKS; w += 1) cols.push(days.slice(w * 7, w * 7 + 7));
    return cols;
  }, [days]);

  const monthLabels = useMemo(
    () =>
      columns.map((week) => {
        const first = week.find((d) => parseDay(d.date).getDate() === 1);
        return first ? monthShort.format(parseDay(first.date)) : "";
      }),
    [columns],
  );

  const showTip = useCallback((index: number, el: HTMLElement) => {
    const grid = gridRef.current;
    if (!grid) return;
    const width = grid.clientWidth;
    const half = 104; // tooltip is w-52
    const raw = el.offsetLeft + el.offsetWidth / 2;
    const x = Math.max(half, Math.min(width - half, raw));
    // Top rows open below the cell, bottom rows open above it, so the tooltip
    // never covers the heading and stays inside the card.
    const row = index % 7;
    const below = row <= 3;
    const y = below ? el.offsetTop + el.offsetHeight + 8 : el.offsetTop - 8;
    setTip({ index, x, y, below });
  }, []);

  const hideTip = useCallback(() => setTip(null), []);

  // Close the tooltip when the page scrolls under a hovered cell.
  useEffect(() => {
    if (!tip) return;
    const onScroll = () => setTip(null);
    window.addEventListener("scroll", onScroll, { passive: true });
    return () => window.removeEventListener("scroll", onScroll);
  }, [tip]);

  const moveFocus = (from: number, delta: number) => {
    const next = Math.max(0, Math.min(lastPastIndex, from + delta));
    const el = cellRefs.current[next];
    if (el) {
      setFocusIndex(next);
      el.focus();
    }
  };

  const onKeyDown = (event: React.KeyboardEvent<HTMLButtonElement>, index: number) => {
    const moves: Record<string, number> = {
      ArrowRight: 7,
      ArrowLeft: -7,
      ArrowDown: 1,
      ArrowUp: -1,
    };
    if (event.key in moves) {
      event.preventDefault();
      moveFocus(index, moves[event.key]);
    } else if (event.key === "Home") {
      event.preventDefault();
      moveFocus(index, -index);
    } else if (event.key === "End") {
      event.preventDefault();
      moveFocus(index, lastPastIndex - index);
    }
  };

  const tipDay = tip && days[tip.index] ? days[tip.index] : null;
  const tipRows = tipDay ? tooltipRows(tipDay) : null;

  return (
    <section aria-labelledby="heatmap-heading" className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
      <div className="flex flex-wrap items-start justify-between gap-x-3 gap-y-1">
        <div>
          <h2 id="heatmap-heading" className="flex items-center gap-2 font-display text-xl font-medium text-ink">
            <CalendarRange className="h-5 w-5 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Study activity
          </h2>
          <p className="mt-1 text-sm text-ink-secondary" aria-live="polite">
            {isLoading || isError
              ? "Last 12 weeks"
              : `Last 12 weeks · ${plural(activeDays, "active day", "active days")}`}
          </p>
        </div>
      </div>

      <div className="mt-4 [--cell:12px] [--gap:3px] sm:[--cell:14px] sm:[--gap:4px]">
        <div className="flex gap-2">
          {/* Weekday labels: Mon, Wed, Fri */}
          <div className="grid grid-rows-7 gap-[var(--gap)]" aria-hidden="true">
            {DAY_LABELS.map((label, i) => (
              <span
                key={i}
                className="flex h-[var(--cell)] w-6 items-center text-[10px] leading-none text-ink-tertiary"
              >
                {label}
              </span>
            ))}
          </div>

          <div className="min-w-0">
            {/* Month labels, one per week column that contains the 1st */}
            <div className="grid h-4 grid-cols-[repeat(12,var(--cell))] gap-[var(--gap)]" aria-hidden="true">
              {monthLabels.map((label, i) => (
                <span key={i} className="relative">
                  {label && (
                    <span className="absolute left-0 top-0 whitespace-nowrap text-[10px] leading-none text-ink-tertiary">
                      {label}
                    </span>
                  )}
                </span>
              ))}
            </div>

            <div
              ref={gridRef}
              role="group"
              aria-label="Daily study activity for the last 12 weeks. Use the arrow keys to move between days."
              className="relative grid grid-cols-[repeat(12,var(--cell))] gap-[var(--gap)]"
            >
              {isLoading || !data
                ? Array.from({ length: WEEKS }, (_, w) => (
                    <div key={w} className="grid grid-rows-7 gap-[var(--gap)]" aria-hidden="true">
                      {Array.from({ length: 7 }, (_, d) => (
                        <span
                          key={d}
                          className="block h-[var(--cell)] w-[var(--cell)] animate-pulse rounded-[3px] bg-surface-tertiary dark:bg-white/[0.06]"
                        />
                      ))}
                    </div>
                  ))
                : columns.map((week, w) => (
                    <div key={w} className="grid grid-rows-7 gap-[var(--gap)]">
                      {week.map((day, d) => {
                        const index = w * 7 + d;
                        if (day.is_future) {
                          // Days that have not happened yet stay blank; they are not zeros.
                          return <span key={day.date} aria-hidden="true" className="block h-[var(--cell)] w-[var(--cell)]" />;
                        }
                        const level = Math.max(0, Math.min(4, day.level));
                        return (
                          <button
                            key={day.date}
                            ref={(el) => {
                              cellRefs.current[index] = el;
                            }}
                            type="button"
                            tabIndex={index === tabbable ? 0 : -1}
                            aria-label={dayLabel(day)}
                            aria-describedby={tip?.index === index ? "heatmap-tooltip" : undefined}
                            onMouseEnter={(e) => showTip(index, e.currentTarget)}
                            onMouseLeave={hideTip}
                            onFocus={(e) => {
                              setFocusIndex(index);
                              showTip(index, e.currentTarget);
                            }}
                            onBlur={hideTip}
                            onKeyDown={(e) => onKeyDown(e, index)}
                            className={cn(
                              "block h-[var(--cell)] w-[var(--cell)] cursor-pointer rounded-[3px] p-0 transition-colors",
                              "hover:ring-2 hover:ring-coral-400/70 dark:hover:ring-coral-400/60",
                              LEVEL_CLASS[level],
                            )}
                          />
                        );
                      })}
                    </div>
                  ))}

              {tip && tipDay && tipRows && !isLoading && (
                <div
                  id="heatmap-tooltip"
                  role="tooltip"
                  style={{ left: tip.x, top: tip.y }}
                  className={cn(
                    "pointer-events-none absolute z-20 w-52 -translate-x-1/2 rounded-xl border border-border bg-surface p-2.5 text-left shadow-lg",
                    tip.below ? "" : "-translate-y-full",
                  )}
                >
                  <p className="text-[11px] font-semibold leading-snug text-ink">
                    {tipDay.is_today ? "Today · " : ""}
                    {longDate.format(parseDay(tipDay.date))}
                  </p>
                  <p className="mt-0.5 text-[11px] leading-snug text-ink-secondary">{tipRows.items}</p>
                  {tipRows.minutes && (
                    <p className="text-[11px] leading-snug text-ink-secondary">{tipRows.minutes}</p>
                  )}
                </div>
              )}
            </div>
          </div>
        </div>

        {isError ? (
          <div className="mt-3 flex min-h-[120px] flex-col items-start justify-center gap-2 sm:justify-center">
            <p className="text-sm text-ink-secondary">Study activity is not available right now.</p>
            <button
              type="button"
              onClick={() => refetch()}
              className="text-xs font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400"
            >
              Try again
            </button>
          </div>
        ) : (
          <>
            <div className="mt-3 flex flex-wrap items-center justify-between gap-x-3 gap-y-1">
              <div className="flex items-center gap-1.5 text-[11px] text-ink-tertiary" aria-hidden="true">
                <span>Less</span>
                {[0, 1, 2, 3, 4].map((level) => (
                  <span key={level} className={cn("block h-2.5 w-2.5 rounded-[2px]", LEVEL_CLASS[level])} />
                ))}
                <span>More</span>
              </div>
              <p className="text-[11px] leading-none text-ink-tertiary">1 square = 1 day</p>
            </div>
            <p className="mt-2 text-[11px] leading-relaxed text-ink-tertiary">
              A lesson, a practice answer or a quiz counts as one item; the colour deepens with items. Minutes are an
              estimate from recorded lesson and quiz time.
            </p>
          </>
        )}
      </div>
    </section>
  );
}
