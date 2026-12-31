"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { quizzes } from "@/lib/api";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import type { QuizListItem } from "@/lib/types";
import { Timer, ListChecks, Repeat, ArrowRight, GraduationCap, ClipboardList, CheckCircle2 } from "lucide-react";

// Exam ladder order inside a subject: Half-Yearly, then the full-syllabus
// paper, then Pre-Board. Unknown titles keep their API order at the end.
function ladderRank(paper: QuizListItem): number {
  const title = paper.title.toLowerCase();
  if (title.includes("half-yearly")) return 0;
  if (title.includes("full-syllabus")) return 1;
  if (title.includes("pre-board")) return 2;
  return 3;
}

function progressLine(paper: QuizListItem): { text: string; tone: "todo" | "passed" | "tried" | "spent" } {
  const used = paper.attempts_used ?? 0;
  const max = paper.max_attempts ?? null;
  const best = Math.round(paper.best_score ?? 0);
  if (used === 0) return { text: "Not attempted yet", tone: "todo" };
  const bestText = `Best ${Number.isInteger(best) ? best : best.toFixed(1)}%`;
  if (paper.passed) return { text: `Passed · ${bestText}`, tone: "passed" };
  if (max === null) return { text: `Attempted · ${bestText}`, tone: "tried" };
  const left = Math.max(0, max - used);
  if (left === 0) return { text: `No attempts left · ${bestText}`, tone: "spent" };
  return { text: `${left} of ${max} ${left === 1 ? "attempt" : "attempts"} left · ${bestText}`, tone: "tried" };
}

const TONE_CLASS: Record<string, string> = {
  todo: "text-ink-tertiary",
  passed: "text-emerald-700 dark:text-emerald-400",
  tried: "text-ink-secondary",
  spent: "text-ink-tertiary",
};

export default function ExamsPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["mock-exams"],
    queryFn: () => quizzes.list({ kind: "mock_exam" }),
  });

  if (isLoading) return <PageLoader label="Loading mock papers..." />;
  if (error || !data) {
    return <ErrorState title="Couldn't load mock exams" description="Check your connection and try again." onRetry={() => refetch()} />;
  }

  const papers: QuizListItem[] = data.items;

  // One section per subject so the three papers of a subject sit together.
  const groups: { key: string; title: string; papers: QuizListItem[] }[] = [];
  for (const paper of papers) {
    const key = paper.course_slug || paper.course_title || "other";
    let group = groups.find((g) => g.key === key);
    if (!group) {
      group = { key, title: paper.course_title || "Other subject", papers: [] };
      groups.push(group);
    }
    group.papers.push(paper);
  }
  for (const group of groups) {
    group.papers.sort((a, b) => ladderRank(a) - ladderRank(b));
  }

  return (
    <div className="mx-auto max-w-4xl space-y-7">
      <PageHeader
        title="Mock exams"
        description="Full papers with a clock, a fixed number of attempts and the same review as a real exam. The paper submits on its own when time runs out."
      >
        <div className="mt-5 flex flex-wrap items-center gap-2" role="group" aria-label="Assessment type">
          <Link
            href="/quizzes"
            className="inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm font-medium text-ink-secondary ring-1 ring-inset ring-border transition-colors hover:text-ink hover:ring-coral-300 dark:hover:ring-coral-500/40"
          >
            <ClipboardList className="h-3.5 w-3.5" aria-hidden="true" /> Quizzes
          </Link>
          <Link
            href="/exams"
            aria-current="page"
            className="inline-flex items-center gap-1.5 rounded-full bg-coral-500 px-3.5 py-1.5 text-sm font-medium text-on-coral"
          >
            <GraduationCap className="h-3.5 w-3.5" aria-hidden="true" /> Mock exams
          </Link>
        </div>
      </PageHeader>

      {papers.length === 0 ? (
        <EmptyState
          title="No mock papers yet"
          description="Mock papers will appear here once they are published."
          icon={<GraduationCap className="h-5 w-5" />}
        />
      ) : (
        <div className="space-y-9">
          {groups.map((group) => (
            <section key={group.key} aria-labelledby={`subject-${group.key}`} className="space-y-4">
              <div className="flex flex-wrap items-baseline justify-between gap-x-3 gap-y-1 border-b border-border pb-2">
                <h2 id={`subject-${group.key}`} className="font-display text-lg font-medium text-ink">
                  {group.title}
                </h2>
                <span className="text-xs tabular-nums text-ink-tertiary">
                  {group.papers.length} {group.papers.length === 1 ? "paper" : "papers"}
                </span>
              </div>
              {group.papers.map((paper) => {
                const progress = progressLine(paper);
                return (
                  <article key={paper.id} className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="rounded-full bg-red-500/10 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.1em] text-red-700 dark:text-red-400">
                        Mock exam
                      </span>
                      <span className="ml-auto text-xs tabular-nums text-ink-tertiary">Pass {paper.passing_score}%</span>
                    </div>
                    <h3 className="mt-2.5 font-display text-xl font-medium leading-snug text-ink sm:text-2xl">{paper.title}</h3>
                    {paper.description && <p className="mt-1.5 text-sm leading-relaxed text-ink-secondary">{paper.description}</p>}

                    <div className="mt-4 flex flex-wrap gap-x-6 gap-y-2.5 text-sm text-ink-secondary">
                      <span className="flex items-center gap-1.5">
                        <Timer className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                        {paper.time_limit_minutes ? `${paper.time_limit_minutes} min` : "Untimed"}
                      </span>
                      <span className="flex items-center gap-1.5">
                        <ListChecks className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                        {paper.question_count} questions
                      </span>
                      <span className="flex items-center gap-1.5">
                        <Repeat className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                        {paper.max_attempts ? `${paper.max_attempts} attempts` : "Unlimited attempts"}
                      </span>
                    </div>

                    <p className={`mt-3 flex items-center gap-1.5 text-sm font-medium ${TONE_CLASS[progress.tone]}`}>
                      {progress.tone === "passed" && <CheckCircle2 className="h-4 w-4" aria-hidden="true" />}
                      <span>
                        <span className="sr-only">Your progress: </span>
                        {progress.text}
                      </span>
                    </p>

                    <div className="mt-4 rounded-xl bg-surface-secondary px-4 py-3 dark:bg-white/[0.03]">
                      <p className="text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">Before you start</p>
                      <p className="mt-1 text-sm leading-relaxed text-ink-secondary">
                        {paper.instructions ||
                          "The clock starts when you begin. The paper submits automatically at the limit; you can review explanations after submitting."}
                      </p>
                    </div>

                    <div className="mt-5 flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
                      <p className="text-xs text-ink-tertiary">
                        For written practice, use{" "}
                        <Link href="/practice" className="font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400">
                          Practice
                        </Link>
                        .
                      </p>
                      <Link
                        href={`/quizzes/${paper.id}`}
                        className="inline-flex h-10 items-center justify-center gap-2 rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600 active:scale-[0.98]"
                      >
                        Open exam <ArrowRight className="h-4 w-4" aria-hidden="true" />
                      </Link>
                    </div>
                  </article>
                );
              })}
            </section>
          ))}
        </div>
      )}

      <p className="flex items-center justify-center gap-1.5 text-sm text-ink-secondary">
        <ClipboardList className="h-4 w-4" aria-hidden="true" />
        Also available:{" "}
        <Link href="/quizzes" className="font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400">
          short topic quizzes
        </Link>
      </p>
    </div>
  );
}
