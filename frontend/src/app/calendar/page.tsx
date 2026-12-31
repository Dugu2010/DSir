"use client";

import { useMemo, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { classroom, courses } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, ErrorState, EmptyState } from "@/components/ui/States";
import { Button } from "@/components/ui/Button";
import { CalendarDays, Plus, MapPin, Clock, ChevronLeft, ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";
import type { CalendarEventItem } from "@/lib/types";

const TYPE_STYLES: Record<string, string> = {
  class: "bg-sky-500/10 text-sky-700 dark:text-sky-400",
  exam: "bg-red-500/10 text-red-700 dark:text-red-400",
  assignment: "bg-amber-500/10 text-amber-800 dark:text-amber-400",
  holiday: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400",
  event: "bg-coral-500/10 text-coral-700 dark:text-coral-400",
};

const fieldClass =
  "w-full rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm text-ink outline-none placeholder:text-ink-tertiary focus:border-coral-400 focus:ring-2 focus:ring-coral-500/30";

function startOfMonth(date: Date) {
  return new Date(date.getFullYear(), date.getMonth(), 1);
}

function endOfMonth(date: Date) {
  return new Date(date.getFullYear(), date.getMonth() + 1, 0, 23, 59, 59);
}

function sameDay(a: Date, b: Date) {
  return a.getFullYear() === b.getFullYear() && a.getMonth() === b.getMonth() && a.getDate() === b.getDate();
}

export default function CalendarPage() {
  const { user } = useAuth();
  const staff = user?.role === "teacher" || user?.role === "admin" || user?.role === "superadmin";
  const queryClient = useQueryClient();
  const [month, setMonth] = useState(() => startOfMonth(new Date()));
  const [selected, setSelected] = useState(() => new Date());
  const [composerOpen, setComposerOpen] = useState(false);

  const rangeStart = startOfMonth(month);
  const rangeEnd = endOfMonth(month);

  const events = useQuery({
    queryKey: ["classroom-calendar", rangeStart.toISOString()],
    queryFn: () => classroom.calendar({ start: rangeStart.toISOString(), end: rangeEnd.toISOString() }),
  });

  const courseList = useQuery({
    queryKey: ["courses-for-classroom"],
    queryFn: () => courses.list(),
    enabled: staff,
  });

  const createEvent = useMutation({
    mutationFn: (payload: Parameters<typeof classroom.createEvent>[0]) => classroom.createEvent(payload),
    onSuccess: () => {
      setComposerOpen(false);
      queryClient.invalidateQueries({ queryKey: ["classroom-calendar"] });
    },
  });

  const cells = useMemo(() => {
    const first = startOfMonth(month);
    const offset = first.getDay();
    const daysInMonth = endOfMonth(month).getDate();
    const list: (Date | null)[] = Array.from({ length: offset }, () => null);
    for (let day = 1; day <= daysInMonth; day += 1) {
      list.push(new Date(month.getFullYear(), month.getMonth(), day));
    }
    while (list.length % 7 !== 0) list.push(null);
    return list;
  }, [month]);

  const all: CalendarEventItem[] = events.data ?? [];
  const dayEvents = all.filter((event) => sameDay(new Date(event.starts_at), selected));
  const today = new Date();

  const moveMonth = (offset: number) => {
    const d = new Date(month);
    d.setMonth(d.getMonth() + offset);
    setMonth(startOfMonth(d));
  };

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <PageHeader
        title="Calendar"
        description="Classes, deadlines and exams in one place. Pick a day to see what is on."
        actions={
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="outline" onClick={() => { const now = new Date(); setMonth(startOfMonth(now)); setSelected(now); }}>
              Today
            </Button>
            {staff && (
              <Button size="sm" leftIcon={<Plus className="h-4 w-4" />} onClick={() => setComposerOpen((v) => !v)} aria-expanded={composerOpen}>
                Add event
              </Button>
            )}
          </div>
        }
      />

      {staff && composerOpen && (
        <form
          className="grid gap-3 rounded-2xl border border-border bg-surface p-5 sm:grid-cols-2"
          onSubmit={(event) => {
            event.preventDefault();
            const form = new FormData(event.currentTarget);
            const starts = String(form.get("starts_at"));
            createEvent.mutate({
              title: String(form.get("title")),
              starts_at: new Date(starts).toISOString(),
              ends_at: new Date(new Date(starts).getTime() + 60 * 60 * 1000).toISOString(),
              description: String(form.get("description") || "") || undefined,
              event_type: String(form.get("event_type")) as "class" | "exam" | "assignment" | "holiday" | "event",
              course_id: String(form.get("course_id") || "") || undefined,
              location: String(form.get("location") || "") || undefined,
            });
          }}
        >
          <input name="title" required placeholder="Event title" aria-label="Event title" className={fieldClass} />
          <input name="starts_at" type="datetime-local" required aria-label="Start date and time" className={fieldClass} />
          <select name="event_type" defaultValue="class" aria-label="Event type" className={fieldClass}>
            <option value="class">Class</option>
            <option value="exam">Exam</option>
            <option value="assignment">Deadline</option>
            <option value="holiday">Holiday</option>
            <option value="event">Event</option>
          </select>
          <select name="course_id" defaultValue="" aria-label="Course" className={fieldClass}>
            <option value="">Whole school</option>
            {(courseList.data?.items ?? []).map((course) => (
              <option key={course.id} value={course.id}>{course.title}</option>
            ))}
          </select>
          <input name="location" placeholder="Location (optional)" aria-label="Location" className={fieldClass} />
          <input name="description" placeholder="Notes (optional)" aria-label="Notes" className={fieldClass} />
          <div className="flex justify-end gap-2 sm:col-span-2">
            <Button type="button" variant="ghost" size="sm" onClick={() => setComposerOpen(false)}>Cancel</Button>
            <Button type="submit" size="sm" loading={createEvent.isPending}>Save event</Button>
          </div>
          {createEvent.isError && (
            <p role="alert" className="text-sm text-red-600 sm:col-span-2">
              {(createEvent.error as Error)?.message || "Could not create the event."}
            </p>
          )}
        </form>
      )}

      {events.isLoading ? (
        <PageLoader label="Loading the calendar..." />
      ) : events.error || !events.data ? (
        <ErrorState title="Couldn't load the calendar" description="Check your connection and try again." onRetry={() => events.refetch()} />
      ) : (
        <div className="grid items-start gap-5 lg:grid-cols-[minmax(0,1fr)_300px]">
          <section className="overflow-hidden rounded-2xl border border-border bg-surface" aria-label="Month view">
            <div className="flex items-center justify-between gap-3 border-b border-border px-4 py-3">
              <h2 className="font-display text-lg font-medium text-ink">
                {month.toLocaleDateString(undefined, { month: "long", year: "numeric" })}
              </h2>
              <div className="flex items-center gap-1.5">
                <button
                  type="button"
                  onClick={() => moveMonth(-1)}
                  className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                  aria-label="Previous month"
                >
                  <ChevronLeft className="h-4 w-4" aria-hidden="true" />
                </button>
                <button
                  type="button"
                  onClick={() => moveMonth(1)}
                  className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                  aria-label="Next month"
                >
                  <ChevronRight className="h-4 w-4" aria-hidden="true" />
                </button>
              </div>
            </div>
            <div className="grid grid-cols-7 border-b border-border">
              {["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"].map((day) => (
                <div key={day} className="px-1 py-2 text-center text-[11px] font-medium uppercase tracking-[0.1em] text-ink-tertiary">
                  <span className="hidden sm:inline">{day}</span>
                  <span className="sm:hidden">{day[0]}</span>
                </div>
              ))}
            </div>
            <div className="grid grid-cols-7">
              {cells.map((cell, index) => {
                if (!cell) {
                  return <div key={`empty-${index}`} className="min-h-[72px] border-b border-r border-border bg-surface-secondary/40 sm:min-h-[86px] dark:bg-white/[0.01]" />;
                }
                const eventsForDay = all.filter((event) => sameDay(new Date(event.starts_at), cell));
                const isSelected = sameDay(cell, selected);
                const isToday = sameDay(cell, today);
                return (
                  <button
                    key={cell.toISOString()}
                    type="button"
                    onClick={() => setSelected(cell)}
                    aria-label={`${cell.toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}, ${eventsForDay.length} ${eventsForDay.length === 1 ? "event" : "events"}`}
                    aria-pressed={isSelected}
                    className={cn(
                      "min-h-[72px] border-b border-r border-border p-1.5 text-left align-top transition-colors sm:min-h-[86px]",
                      isSelected ? "bg-coral-500/[0.08] ring-1 ring-inset ring-coral-500/50" : "hover:bg-surface-secondary dark:hover:bg-white/[0.03]"
                    )}
                  >
                    <span
                      className={cn(
                        "inline-flex h-6 w-6 items-center justify-center rounded-full text-xs tabular-nums",
                        isToday ? "bg-coral-500 font-semibold text-on-coral" : "text-ink-secondary"
                      )}
                    >
                      {cell.getDate()}
                    </span>
                    <span className="mt-0.5 block space-y-0.5">
                      {eventsForDay.slice(0, 2).map((event) => (
                        <span
                          key={event.id}
                          className={cn("block truncate rounded px-1 py-0.5 text-[10px] font-medium", TYPE_STYLES[event.event_type] || TYPE_STYLES.event)}
                        >
                          {event.title}
                        </span>
                      ))}
                      {eventsForDay.length > 2 && (
                        <span className="block px-1 text-[10px] text-ink-tertiary">+{eventsForDay.length - 2} more</span>
                      )}
                    </span>
                  </button>
                );
              })}
            </div>
          </section>

          <aside className="rounded-2xl border border-border bg-surface p-5 lg:sticky lg:top-24" aria-label="Events for the selected day">
            <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
              <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" />
              {selected.toLocaleDateString(undefined, { weekday: "long", day: "numeric", month: "long" })}
            </p>
            {dayEvents.length === 0 ? (
              <div className="mt-3">
                <EmptyState title="Nothing this day" description="Pick another date or add an event." className="py-8" />
              </div>
            ) : (
              <ul className="mt-4 space-y-3">
                {dayEvents.map((event) => (
                  <li key={event.id} className="rounded-xl bg-surface-secondary p-3.5 dark:bg-white/[0.04]">
                    <div className="flex items-center justify-between gap-2">
                      <span className={cn("rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide", TYPE_STYLES[event.event_type] || TYPE_STYLES.event)}>
                        {event.event_type}
                      </span>
                      <span className="flex items-center gap-1 text-[11px] tabular-nums text-ink-tertiary">
                        <Clock className="h-3 w-3" aria-hidden="true" />
                        {new Date(event.starts_at).toLocaleTimeString(undefined, { hour: "2-digit", minute: "2-digit" })}
                      </span>
                    </div>
                    <p className="mt-2 text-sm font-medium text-ink">{event.title}</p>
                    {event.course_title && <p className="mt-0.5 text-xs text-ink-tertiary">{event.course_title}</p>}
                    {event.location && (
                      <p className="mt-1 flex items-center gap-1 text-xs text-ink-secondary">
                        <MapPin className="h-3 w-3" aria-hidden="true" /> {event.location}
                      </p>
                    )}
                    {event.description && <p className="mt-1.5 text-xs leading-relaxed text-ink-secondary">{event.description}</p>}
                  </li>
                ))}
              </ul>
            )}
            <div className="mt-4 flex flex-wrap gap-1.5 border-t border-border pt-3.5">
              {Object.keys(TYPE_STYLES).map((type) => (
                <span key={type} className={cn("rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase tracking-wide", TYPE_STYLES[type])}>
                  {type}
                </span>
              ))}
            </div>
          </aside>
        </div>
      )}
    </div>
  );
}
