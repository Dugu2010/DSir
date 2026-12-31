"use client";

import { useQuery } from "@tanstack/react-query";
import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { practice as practiceApi } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { PageHeader, SectionHeading } from "@/components/ui/PageHeader";
import { ErrorState, EmptyState } from "@/components/ui/States";
import { Segmented } from "@/components/ui/Tabs";
import {
  Code2, Bug, Wrench, Zap, Clock, Star, ArrowRight, TerminalSquare,
  Calculator, RotateCcw, PenLine, Play, ListChecks,
} from "lucide-react";
import type { Mistake, PracticeSubject } from "@/lib/types";

// "CBSE Class 11 Accountancy — Full Course" -> "Accountancy".
function shortSubject(title: string): string {
  return title.replace(/^CBSE Class 11\s+/i, "").replace(/\s+—\s+Full Course$/i, "").trim() || title;
}

const typeIcons: Record<string, React.ElementType> = {
  numeric_answer: Calculator,
  short_answer: PenLine,
  output_prediction: Zap,
  debugging: Bug,
  code_completion: Code2,
  bug_fixing: Bug,
  refactoring: Wrench,
  optimization: Zap,
};

const typeLabels: Record<string, string> = {
  numeric_answer: "Numerical Problem",
  short_answer: "Short Answer",
  output_prediction: "Output Prediction",
  debugging: "Debugging",
  code_completion: "Code Completion",
  bug_fixing: "Bug Fixing",
  refactoring: "Refactoring",
  optimization: "Optimization",
};

const difficultyColors: Record<string, string> = {
  easy: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400",
  medium: "bg-amber-500/10 text-amber-700 dark:text-amber-400",
  hard: "bg-red-500/10 text-red-700 dark:text-red-400",
};

export default function PracticePage() {
  const [difficulty, setDifficulty] = useState("");
  const [exerciseType, setExerciseType] = useState("");
  const [course, setCourse] = useState("");
  const [visibleCount, setVisibleCount] = useState(12);

  // "Practise this chapter" links arrive as /practice?course=<course slug>.
  useEffect(() => {
    const fromUrl = new URLSearchParams(window.location.search).get("course");
    if (fromUrl) setCourse(fromUrl);
  }, []);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["exercises", difficulty, exerciseType, course],
    queryFn: () =>
      practiceApi.listExercises({
        ...(difficulty && { difficulty }),
        ...(exerciseType && { exercise_type: exerciseType }),
        ...(course && { course }),
      }),
  });

  const { data: mistakes } = useQuery<Mistake[]>({
    queryKey: ["mistakes", "due"],
    queryFn: () => practiceApi.getMistakes({ due_only: true, limit: 12 }),
  });

  // Subjects (courses) that have practice questions, with counts.
  const { data: subjects } = useQuery<PracticeSubject[]>({
    queryKey: ["practice-subjects"],
    queryFn: () => practiceApi.subjects(),
  });

  const subjectOptions = useMemo(
    () => [
      { value: "", label: "All subjects" },
      ...(subjects ?? []).map((s) => ({
        value: s.slug,
        label: shortSubject(s.title),
        count: s.exercise_count,
      })),
    ],
    [subjects]
  );
  const activeSubject = subjects?.find((s) => s.slug === course) ?? null;
  const subjectName = (slug?: string | null, title?: string | null) =>
    slug ? shortSubject(subjects?.find((s) => s.slug === slug)?.title ?? title ?? "") : title ?? "";

  const exercises = data?.items ?? [];
  const shownExercises = exercises.slice(0, visibleCount);
  // With a subject chosen, "Start practising" starts that subject's first
  // question (not a due mistake from another subject).
  const firstExerciseId = course ? exercises[0]?.id : mistakes?.[0]?.exercise_id ?? exercises[0]?.id;
  const hasFilters = Boolean(difficulty || exerciseType || course);

  const levelOptions = useMemo(
    () => [
      { value: "", label: "All levels" },
      { value: "easy", label: "Easy" },
      { value: "medium", label: "Medium" },
      { value: "hard", label: "Hard" },
    ],
    []
  );

  const typeOptions = useMemo(
    () => [
      { value: "", label: "All types" },
      ...Object.entries(typeLabels).map(([value, label]) => ({ value, label })),
    ],
    []
  );

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      <PageHeader
        title="Practice"
        description="One question at a time. Get an answer, see why it is right or wrong, and try again. Missed questions come back to you later."
        actions={
          <>
            <Link href="/practice/workspace">
              <Button variant="outline" leftIcon={<TerminalSquare className="h-4 w-4" />}>
                Code workspace
              </Button>
            </Link>
            {firstExerciseId ? (
              <Link href={`/practice/${firstExerciseId}`}>
                <Button leftIcon={<Play className="h-4 w-4" />}>Start practising</Button>
              </Link>
            ) : (
              <Button disabled leftIcon={<Play className="h-4 w-4" />}>Start practising</Button>
            )}
          </>
        }
      />

      {/* Due for review */}
      {mistakes && mistakes.length > 0 && (
        <section aria-labelledby="due-heading">
          <SectionHeading
            id="due-heading"
            title="Review your mistakes"
            description="These questions were missed earlier. Answer them again to clear them."
          />
          <div className="overflow-hidden rounded-2xl border border-border bg-surface">
            <ul className="divide-y divide-border">
              {mistakes.map((mistake) => (
                <li key={mistake.submission_id}>
                  <Link
                    href={`/practice/${mistake.exercise_id}`}
                    className="group flex items-center gap-4 px-5 py-3.5 transition-colors hover:bg-surface-secondary/60"
                  >
                    <span className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-xl bg-amber-500/10 text-amber-700 dark:text-amber-400" aria-hidden="true">
                      <RotateCcw className="h-4 w-4" />
                    </span>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-ink group-hover:text-coral-700 dark:group-hover:text-coral-400">
                        {mistake.exercise_title}
                      </p>
                      <p className="mt-0.5 text-xs text-ink-tertiary">
                        Attempt {mistake.attempt_number} · review {mistake.review_stage} of 5 · comes back every {mistake.interval_days} {mistake.interval_days === 1 ? "day" : "days"}
                      </p>
                    </div>
                    <Badge size="sm" variant={mistake.days_overdue > 0 ? "danger" : "warning"}>
                      {mistake.days_overdue > 0 ? `${mistake.days_overdue}d late` : "Due"}
                    </Badge>
                    <ArrowRight className="h-4 w-4 flex-shrink-0 text-ink-tertiary transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </section>
      )}

      {/* Exercise library */}
      <section aria-labelledby="exercises-heading">
        <SectionHeading
          id="exercises-heading"
          title="Choose a question"
          description={
            activeSubject
              ? `${shortSubject(activeSubject.title)} · short written answers and numerical problems.`
              : "Short written answers, numerical problems and code exercises."
          }
          action={
            <span className="hidden items-center gap-1.5 text-xs text-ink-tertiary sm:inline-flex">
              <ListChecks className="h-3.5 w-3.5" aria-hidden="true" />
              {data?.total ?? 0} questions
            </span>
          }
        />

        <div className="mb-5 space-y-2">
          <Segmented
            options={subjectOptions}
            value={course}
            onChange={(v) => {
              setCourse(v);
              setVisibleCount(12);
            }}
            ariaLabel="Filter by subject"
          />
          <Segmented options={levelOptions} value={difficulty} onChange={(v) => { setDifficulty(v); setVisibleCount(12); }} ariaLabel="Filter by level" />
          <Segmented options={typeOptions} value={exerciseType} onChange={(v) => { setExerciseType(v); setVisibleCount(12); }} ariaLabel="Filter by question type" />
          {hasFilters && (
            <button
              type="button"
              onClick={() => {
                setDifficulty("");
                setExerciseType("");
                setCourse("");
              }}
              className="text-xs font-medium text-coral-700 hover:underline dark:text-coral-400"
            >
              Clear filters
            </button>
          )}
        </div>

        {error && (
          <ErrorState
            title="Couldn't load questions"
            description="Check your connection and try again."
            onRetry={() => refetch()}
          />
        )}

        {isLoading ? (
          <div className="grid gap-4 md:grid-cols-2">
            {Array.from({ length: 6 }).map((_, i) => (
              <CardSkeleton key={i} />
            ))}
          </div>
        ) : !error && exercises.length > 0 ? (
          <div className="grid gap-4 md:grid-cols-2">
            {shownExercises.map((ex) => {
              const Icon = typeIcons[ex.exercise_type] || Code2;
              return (
                <Link key={ex.id} href={`/practice/${ex.id}`} className="group block rounded-2xl">
                  <Card hover padding="md" className="flex h-full flex-col">
                    <div className="flex items-start justify-between gap-3">
                      <span className="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                        <Icon className="h-[18px] w-[18px]" />
                      </span>
                      <Badge size="sm" className={difficultyColors[ex.difficulty] || ""}>{ex.difficulty}</Badge>
                    </div>
                    <h3 className="mt-3 font-display text-lg font-medium leading-snug text-ink transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400">
                      {ex.title}
                    </h3>
                    <p className="mt-1 line-clamp-2 text-sm leading-relaxed text-ink-secondary">{ex.description}</p>
                    <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-tertiary">
                      {(ex.course_slug || ex.course_title) && (
                        <span className="font-medium text-ink-secondary">
                          {subjectName(ex.course_slug, ex.course_title)}
                        </span>
                      )}
                      <span>{typeLabels[ex.exercise_type] || ex.exercise_type}</span>
                      <span className="flex items-center gap-1">
                        <Star className="h-3 w-3" aria-hidden="true" /> {ex.points} XP
                      </span>
                      {ex.estimated_duration_minutes && (
                        <span className="flex items-center gap-1">
                          <Clock className="h-3 w-3" aria-hidden="true" /> {ex.estimated_duration_minutes} min
                        </span>
                      )}
                      <span className="ml-auto inline-flex items-center gap-1 font-medium text-coral-700 dark:text-coral-400">
                        Start <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
                      </span>
                    </div>
                  </Card>
                </Link>
              );
            })}
          </div>
        ) : null}

        {!error && !isLoading && exercises.length > visibleCount && (
          <div className="flex justify-center">
            <Button variant="outline" onClick={() => setVisibleCount((count) => count + 12)}>
              Show more ({exercises.length - visibleCount} left)
            </Button>
          </div>
        )}

        {!error && !isLoading && exercises.length === 0 ? (
          <EmptyState
            icon={<Code2 className="h-5 w-5" />}
            title="No questions match these filters"
            description="Try another subject, level or question type."
            action={
              <Button
                variant="outline"
                onClick={() => {
                  setDifficulty("");
                  setExerciseType("");
                  setCourse("");
                }}
              >
                Clear filters
              </Button>
            }
          />
        ) : null}
      </section>
    </div>
  );
}
