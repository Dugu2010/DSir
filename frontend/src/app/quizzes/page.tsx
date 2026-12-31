"use client";

import { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { quizzes } from "@/lib/api";
import { PageHeader } from "@/components/ui/PageHeader";
import { Segmented } from "@/components/ui/Tabs";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import { ClipboardList, ArrowRight, Timer, GraduationCap } from "lucide-react";
import { cn } from "@/lib/utils";
import type { QuizListItem } from "@/lib/types";

const SUBJECT_ORDER = [
  "cbse-class-11-accountancy",
  "cbse-class-11-business-studies",
  "cbse-class-11-economics",
  "cbse-class-11-english-core",
  "cbse-class-11-computer-science",
];

const SUBJECT_LABEL: Record<string, string> = {
  "cbse-class-11-accountancy": "Accountancy",
  "cbse-class-11-business-studies": "Business Studies",
  "cbse-class-11-economics": "Economics",
  "cbse-class-11-english-core": "English Core",
  "cbse-class-11-computer-science": "Computer Science",
};

function moduleOrder(title: string) {
  const match = title.match(/^Module\s+(\d+)/i);
  return match ? Number(match[1]) : 999;
}

function QuizCard({ quiz }: { quiz: QuizListItem }) {
  return (
    <li>
      <Link
        href={`/quizzes/${quiz.id}`}
        className="group flex h-full min-w-0 flex-col rounded-2xl border border-border bg-surface p-5 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
      >
        {quiz.course_title && (
          <p className="mb-1.5 line-clamp-1 text-[11px] font-medium uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
            {quiz.course_title}
          </p>
        )}
        <h3 className="font-display text-lg font-medium leading-snug text-ink transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400">
          {quiz.title}
        </h3>
        {quiz.description && (
          <p className="mt-1 line-clamp-2 text-sm leading-relaxed text-ink-secondary">{quiz.description}</p>
        )}
        <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-border pt-3.5 text-xs text-ink-tertiary">
          <span className="tabular-nums">{quiz.question_count} questions</span>
          <span className="tabular-nums">Pass {quiz.passing_score}%</span>
          <span className="flex items-center gap-1 tabular-nums">
            <Timer className="h-3.5 w-3.5" aria-hidden="true" />
            {quiz.time_limit_minutes ? `${quiz.time_limit_minutes} min` : "Untimed"}
          </span>
          <span className="ml-auto inline-flex items-center gap-1 font-medium text-coral-700 transition-all group-hover:gap-2 dark:text-coral-400">
            Start quiz <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
          </span>
        </div>
      </Link>
    </li>
  );
}

export default function QuizzesPage() {
  const [subject, setSubject] = useState("all");
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["quizzes"],
    queryFn: () => quizzes.list(),
  });

  const allItems: QuizListItem[] = data?.items ?? [];
  // Only current CBSE subjects belong here; archived tracks (for example the
  // retired Python course) stay out of the catalog.
  const items = useMemo(
    () =>
      allItems
        .filter((quiz) => {
          const slug = quiz.course_slug || "";
          return SUBJECT_ORDER.includes(slug);
        })
        .sort((a, b) => {
          const sa = SUBJECT_ORDER.indexOf(a.course_slug || "");
          const sb = SUBJECT_ORDER.indexOf(b.course_slug || "");
          return sa - sb || moduleOrder(a.title) - moduleOrder(b.title) || a.title.localeCompare(b.title);
        }),
    [allItems]
  );

  const subjectOptions = useMemo(() => {
    const present = SUBJECT_ORDER.filter((slug) => items.some((quiz) => quiz.course_slug === slug));
    return [
      { value: "all", label: "All subjects", count: items.length },
      ...present.map((slug) => ({
        value: slug,
        label: SUBJECT_LABEL[slug],
        count: items.filter((quiz) => quiz.course_slug === slug).length,
      })),
    ];
  }, [items]);

  const visible = subject === "all" ? items : items.filter((quiz) => quiz.course_slug === subject);
  const groups = SUBJECT_ORDER.filter((slug) => visible.some((quiz) => quiz.course_slug === slug)).map((slug) => ({
    slug,
    label: SUBJECT_LABEL[slug],
    quizzes: visible.filter((quiz) => quiz.course_slug === slug),
  }));

  return (
    <div className="mx-auto max-w-4xl space-y-7">
      <PageHeader
        title="Quizzes"
        description="Short tests to check what you remember. Each one is marked at once, and you can review every answer."
      >
        <div className="mt-5 flex flex-wrap items-center gap-2" role="group" aria-label="Assessment type">
          <Link
            href="/quizzes"
            aria-current="page"
            className="inline-flex items-center gap-1.5 rounded-full bg-coral-500 px-3.5 py-1.5 text-sm font-medium text-on-coral"
          >
            <ClipboardList className="h-3.5 w-3.5" aria-hidden="true" /> Quizzes
          </Link>
          <Link
            href="/exams"
            className="inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-sm font-medium text-ink-secondary ring-1 ring-inset ring-border transition-colors hover:text-ink hover:ring-coral-300 dark:hover:ring-coral-500/40"
          >
            <GraduationCap className="h-3.5 w-3.5" aria-hidden="true" /> Mock exams
          </Link>
        </div>
      </PageHeader>

      {isLoading ? (
        <PageLoader label="Loading quizzes..." />
      ) : error || !data ? (
        <ErrorState title="Couldn't load quizzes" description="Check your connection and try again." onRetry={() => refetch()} />
      ) : items.length === 0 ? (
        <EmptyState
          title="No quizzes yet"
          description="Quizzes will appear here once they're published."
          icon={<ClipboardList className="h-5 w-5" />}
        />
      ) : (
        <>
          <Segmented ariaLabel="Filter by subject" options={subjectOptions} value={subject} onChange={setSubject} />

          {groups.length === 0 ? (
            <EmptyState
              title="No quizzes in this subject yet"
              description="Pick another subject, or try a mock exam."
              icon={<ClipboardList className="h-5 w-5" />}
            />
          ) : (
            <div className="space-y-8">
              {groups.map((group) => (
                <section key={group.slug} aria-labelledby={`quizzes-${group.slug}`}>
                  <div className="mb-3 flex items-baseline justify-between gap-3">
                    <h2 id={`quizzes-${group.slug}`} className={cn("font-display text-xl font-medium text-ink")}>
                      {group.label}
                    </h2>
                    <span className="text-xs text-ink-tertiary">
                      {group.quizzes.length} {group.quizzes.length === 1 ? "quiz" : "quizzes"}
                    </span>
                  </div>
                  <ul className="grid gap-3 sm:grid-cols-2">
                    {(subject === "all" && !expanded[group.slug] ? group.quizzes.slice(0, 4) : group.quizzes).map((quiz) => (
                      <QuizCard key={quiz.id} quiz={quiz} />
                    ))}
                  </ul>
                  {subject === "all" && group.quizzes.length > 4 && (
                    <div className="mt-3 flex justify-center">
                      <button
                        type="button"
                        onClick={() => setExpanded((prev) => ({ ...prev, [group.slug]: !prev[group.slug] }))}
                        aria-expanded={!!expanded[group.slug]}
                        className="rounded-full px-4 py-2 text-sm font-medium text-coral-700 transition-colors hover:bg-coral-500/10 dark:text-coral-400"
                      >
                        {expanded[group.slug] ? "Show fewer" : `Show all ${group.quizzes.length} ${group.label} quizzes`}
                      </button>
                    </div>
                  )}
                </section>
              ))}
            </div>
          )}
        </>
      )}
    </div>
  );
}
