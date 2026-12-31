"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { users } from "@/lib/api";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatStrip, Stat } from "@/components/ui/Stat";
import { ProgressRing } from "@/components/ui/ProgressRing";
import { PageLoader, ErrorState, EmptyState } from "@/components/ui/States";
import { Card } from "@/components/ui/Card";
import { ActivityHeatmap } from "@/components/progress/ActivityHeatmap";
import { cn, formatDate, formatNumber, levelProgress } from "@/lib/utils";
import {
  BookOpen, Code2, FolderKanban, Flame, Clock, ArrowRight, Target,
  TrendingUp, ClipboardList, GraduationCap, Award, Layers, CalendarClock,
} from "lucide-react";
import type { Dashboard, KnowledgeItem, UserStats } from "@/lib/types";

function studyTime(seconds: number) {
  if (!seconds) return "0m";
  const minutes = Math.round(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (hours === 0) return `${rest}m`;
  return rest === 0 ? `${hours}h` : `${hours}h ${rest}m`;
}

const levelLabel: Record<string, string> = {
  unseen: "Not seen yet",
  learning: "Learning",
  practicing: "Practising",
  solid: "Solid",
  mastered: "Mastered",
};

const levelBarColor: Record<string, string> = {
  learning: "bg-amber-400",
  practicing: "bg-coral-400",
  solid: "bg-emerald-500",
  mastered: "bg-emerald-600",
};

export default function ProgressPage() {
  const dashboard = useQuery<Dashboard>({
    queryKey: ["dashboard"],
    queryFn: () => users.getDashboard(),
  });
  const statsQuery = useQuery<UserStats>({
    queryKey: ["user-stats"],
    queryFn: () => users.getStats(),
  });
  const knowledge = useQuery<KnowledgeItem[]>({
    queryKey: ["knowledge"],
    queryFn: () => users.getKnowledge(),
    retry: false,
  });

  if (dashboard.isLoading || statsQuery.isLoading) {
    return <PageLoader label="Adding up your progress..." />;
  }
  if (dashboard.error || !dashboard.data || statsQuery.error || !statsQuery.data) {
    return (
      <ErrorState
        title="Couldn't load your progress"
        description="Check your connection and try again."
        onRetry={() => {
          dashboard.refetch();
          statsQuery.refetch();
        }}
      />
    );
  }

  const data = dashboard.data;
  const stats = statsQuery.data;
  const goal = data.daily_goal;
  const doneMinutes = goal?.actual_minutes ?? 0;
  const targetMinutes = goal?.target_minutes ?? 0;
  const goalPct = targetMinutes > 0 ? Math.min(100, Math.round((doneMinutes / targetMinutes) * 100)) : 0;
  // levelProgress can dip below 0 when a level's base XP is not reached yet.
  const levelPct = Math.max(0, Math.min(100, Math.round(levelProgress(stats.total_xp, stats.current_level))));
  const next = data.continue_learning?.[0] ?? null;

  const topics = [...(knowledge.data ?? [])].sort((a, b) => b.mastery_level - a.mastery_level);
  const activeTopics = topics.filter((t) => t.level !== "unseen");
  const strongTopics = activeTopics.filter((t) => t.mastery_level >= 70).length;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader
        title="Progress"
        description="A simple view of what you have learned and where to go next. No walls of numbers."
      >
        <div className="mt-5 flex flex-wrap gap-2">
          {[
            { href: "/quizzes", label: "Quizzes", icon: ClipboardList },
            { href: "/exams", label: "Mock exams", icon: GraduationCap },
            { href: "/achievements", label: "Achievements", icon: Award },
          ].map((link) => {
            const Icon = link.icon;
            return (
              <Link
                key={link.href}
                href={link.href}
                className="inline-flex items-center gap-1.5 rounded-full border border-border bg-surface px-3.5 py-1.5 text-xs font-medium text-ink-secondary transition-colors hover:border-coral-300 hover:text-ink dark:hover:border-coral-500/40"
              >
                <Icon className="h-3.5 w-3.5" aria-hidden="true" /> {link.label}
              </Link>
            );
          })}
        </div>
      </PageHeader>

      {/* Level + today */}
      <Card padding="md">
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center sm:justify-between">
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <span className="rounded-full bg-coral-500/10 px-2.5 py-1 text-xs font-semibold tabular-nums text-coral-700 dark:text-coral-400">
                Level {stats.current_level}
              </span>
              <span className="text-xs text-ink-tertiary">{formatNumber(stats.total_xp)} XP in total</span>
            </div>
            <p className="mt-2.5 text-sm text-ink-secondary">
              {levelPct >= 80
                ? "You are close to the next level. One more lesson or quiz may do it."
                : levelPct >= 40
                  ? "Good pace. Keep going and the next level will come."
                  : "Every lesson and quiz adds XP. Small steps count."}
            </p>
            <div className="mt-3 h-2 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
              <div className="h-full rounded-full bg-coral-500 transition-all" style={{ width: `${levelPct}%` }} />
            </div>
            <p className="mt-1.5 text-xs text-ink-tertiary">{levelPct}% of the way to level {stats.current_level + 1}</p>
          </div>

          <div className="flex items-center gap-4 sm:flex-shrink-0">
            <ProgressRing
              value={goalPct}
              size={84}
              ariaLabel={targetMinutes > 0 ? `${goalPct}% of today's study goal` : "No daily goal set"}
              label={
                <span className="font-display text-lg font-medium leading-none text-ink tabular-nums">
                  {doneMinutes}
                  <span className="text-xs font-normal text-ink-tertiary">/{targetMinutes || "—"}</span>
                </span>
              }
              sublabel={<span className="text-[10px] text-ink-tertiary">min today</span>}
            />
            <div>
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
                <Target className="h-3.5 w-3.5" aria-hidden="true" /> Today
              </p>
              <p className="mt-1 text-sm text-ink">
                {targetMinutes === 0
                  ? "No daily goal yet."
                  : goal?.is_completed
                    ? "Daily goal reached."
                    : `${Math.max(0, targetMinutes - doneMinutes)} min left.`}
              </p>
              <Link
                href="/dashboard"
                className="mt-1 inline-flex items-center gap-1 text-xs font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400"
              >
                {targetMinutes === 0 ? "Set a goal on Today" : "Open Today"} <ArrowRight className="h-3 w-3" aria-hidden="true" />
              </Link>
            </div>
          </div>
        </div>
      </Card>

      <StatStrip className="grid-cols-2 sm:grid-cols-4">
        <Stat label="Lessons done" value={stats.lessons_completed} icon={<BookOpen className="h-3.5 w-3.5" />} />
        <Stat label="Exercises solved" value={stats.exercises_completed} icon={<Code2 className="h-3.5 w-3.5" />} />
        <Stat label="Projects done" value={stats.projects_completed} icon={<FolderKanban className="h-3.5 w-3.5" />} />
        <Stat label="Study time" value={studyTime(stats.total_time_spent_seconds)} icon={<Clock className="h-3.5 w-3.5" />} />
      </StatStrip>

      {/* Streak + next step */}
      <div className="grid gap-3 sm:grid-cols-2">
        <div className="rounded-2xl border border-border bg-surface p-5">
          <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
            <Flame className="h-3.5 w-3.5 text-coral-500" aria-hidden="true" /> Streak
          </p>
          <p className="mt-2 font-display text-3xl font-medium leading-none text-ink tabular-nums">
            {stats.current_streak} <span className="text-base font-normal text-ink-tertiary">{stats.current_streak === 1 ? "day" : "days"}</span>
          </p>
          <p className="mt-2 text-sm text-ink-secondary">
            {stats.current_streak === 0
              ? "Study anything today to start a new streak."
              : stats.longest_streak > stats.current_streak
                ? `Longest streak so far: ${stats.longest_streak} days.`
                : "This is your longest streak. Keep it going."}
          </p>
        </div>

        <div className="rounded-2xl border border-border bg-surface p-5">
          <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
            <Layers className="h-3.5 w-3.5 text-coral-500" aria-hidden="true" /> Next step
          </p>
          {next ? (
            <>
              <p className="mt-2 line-clamp-2 font-display text-lg font-medium leading-snug text-ink">{next.course.title}</p>
              <p className="mt-1 text-sm text-ink-secondary">
                {next.progress_percentage}% complete. Continue where you stopped.
              </p>
              <Link
                href={`/courses/${next.course.slug}`}
                className="mt-3 inline-flex h-9 items-center gap-2 rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
              >
                Continue learning <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </>
          ) : (
            <>
              <p className="mt-2 font-display text-lg font-medium leading-snug text-ink">Pick a subject to begin</p>
              <p className="mt-1 text-sm text-ink-secondary">Your courses and progress will show up here.</p>
              <Link
                href="/courses"
                className="mt-3 inline-flex h-9 items-center gap-2 rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
              >
                Browse courses <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </>
          )}
        </div>
      </div>

      {/* 12-week study activity */}
      <ActivityHeatmap />

      {/* Mastery by topic */}
      <section aria-labelledby="mastery-heading" className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
        <div className="flex flex-wrap items-start justify-between gap-3">
          <div>
            <h2 id="mastery-heading" className="flex items-center gap-2 font-display text-xl font-medium text-ink">
              <TrendingUp className="h-5 w-5 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Topics
            </h2>
            <p className="mt-1 text-sm text-ink-secondary">
              {activeTopics.length > 0
                ? `${activeTopics.length} ${activeTopics.length === 1 ? "topic" : "topics"} practised · ${strongTopics} strong`
                : "Practise questions and the topics you are good at will appear here."}
            </p>
          </div>
          <Link href="/practice" className="text-sm font-medium text-coral-700 hover:underline dark:text-coral-400">
            Practise more
          </Link>
        </div>

        {knowledge.isLoading ? (
          <div className="mt-5 space-y-3" aria-hidden="true">
            {[0, 1, 2].map((i) => (
              <div key={i} className="h-10 animate-pulse rounded-xl bg-surface-secondary" />
            ))}
          </div>
        ) : knowledge.error ? (
          <p className="mt-4 text-sm text-ink-tertiary">Topic data is not available right now.</p>
        ) : activeTopics.length === 0 ? (
          <div className="mt-4">
            <EmptyState
              icon={<Target className="h-5 w-5" />}
              title="No topic data yet"
              description="Answer a few practice questions and this list will show what is solid and what needs work."
              className="py-8"
            />
          </div>
        ) : (
          <ul className="mt-5 space-y-4">
            {activeTopics.slice(0, 8).map((topic) => {
              const pct = Math.max(0, Math.min(100, Math.round(topic.mastery_level)));
              return (
                <li key={topic.slug}>
                  <div className="mb-1.5 flex items-center justify-between gap-3 text-sm">
                    <span className="min-w-0 truncate font-medium text-ink">{topic.topic}</span>
                    <span className="flex flex-shrink-0 items-center gap-2 text-xs text-ink-tertiary">
                      {topic.is_stale && <span className="text-amber-700 dark:text-amber-400">Needs a review</span>}
                      <span className="w-16 text-right">{levelLabel[topic.level] || topic.level}</span>
                    </span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
                    <div className={cn("h-full rounded-full transition-all", levelBarColor[topic.level] || "bg-coral-400")} style={{ width: `${pct}%` }} />
                  </div>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      {/* Recent activity */}
      <section aria-labelledby="activity-heading" className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
        <h2 id="activity-heading" className="flex items-center gap-2 font-display text-xl font-medium text-ink">
          <CalendarClock className="h-5 w-5 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Recent activity
        </h2>
        {data.recent_activity && data.recent_activity.length > 0 ? (
          <ul className="mt-4 divide-y divide-border">
            {data.recent_activity.slice(0, 6).map((item, index) => (
              <li key={`${item.type}-${item.lesson_id ?? index}`} className="flex items-start justify-between gap-3 py-3 first:pt-0 last:pb-0">
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-ink">{item.title}</p>
                  <p className="mt-0.5 text-xs capitalize text-ink-tertiary">{item.type.replace(/_/g, " ")}</p>
                </div>
                {item.at && <span className="flex-shrink-0 text-xs text-ink-tertiary">{formatDate(item.at)}</span>}
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-3 text-sm text-ink-tertiary">
            No activity yet. Finish a lesson or a practice question and it will show up here.
          </p>
        )}
      </section>
    </div>
  );
}
