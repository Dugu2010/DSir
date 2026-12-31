"use client";

import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { quizzes } from "@/lib/api";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import type { QuizListItem } from "@/lib/types";
import { Timer, ListChecks, Repeat, ArrowRight, GraduationCap, ClipboardList } from "lucide-react";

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
        <div className="space-y-4">
          {papers.map((paper) => (
            <article key={paper.id} className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
              <div className="flex flex-wrap items-center gap-2">
                <span className="rounded-full bg-red-500/10 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-[0.1em] text-red-700 dark:text-red-400">
                  Mock exam
                </span>
                {paper.course_title && (
                  <span className="text-xs font-medium uppercase tracking-[0.1em] text-ink-tertiary">{paper.course_title}</span>
                )}
                <span className="ml-auto text-xs tabular-nums text-ink-tertiary">Pass {paper.passing_score}%</span>
              </div>
              <h2 className="mt-2.5 font-display text-xl font-medium leading-snug text-ink sm:text-2xl">{paper.title}</h2>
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
