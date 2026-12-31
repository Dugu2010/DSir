"use client";

import { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { quizzes } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { PageLoader, ErrorState } from "@/components/ui/States";
import {
  ChevronLeft, ChevronRight, CheckCircle, XCircle, Trophy, Timer, Lock,
  Flag, LayoutGrid, RotateCcw, ArrowRight, Clock, Play, BookOpen,
} from "lucide-react";
import { cn } from "@/lib/utils";
import toast from "react-hot-toast";
import type { QuizResult } from "@/lib/types";

const LETTERS = ["A", "B", "C", "D", "E", "F"];

function formatClock(totalSeconds: number) {
  const safe = Math.max(0, Math.floor(totalSeconds));
  const minutes = Math.floor(safe / 60);
  const seconds = safe % 60;
  return `${minutes}:${String(seconds).padStart(2, "0")}`;
}

function formatSpent(totalSeconds: number) {
  const safe = Math.max(0, Math.round(totalSeconds));
  if (safe < 60) return `${safe}s`;
  return `${Math.floor(safe / 60)}m ${safe % 60}s`;
}

function errorStatus(error: unknown): number | undefined {
  return (error as { status?: number } | null)?.status;
}

function errorMessage(error: unknown): string {
  return error instanceof Error && error.message ? error.message : "Submission failed.";
}

export default function QuizPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const queryClient = useQueryClient();

  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [flagged, setFlagged] = useState<Set<string>>(new Set());
  const [currentIdx, setCurrentIdx] = useState(0);
  const [result, setResult] = useState<QuizResult | null>(null);
  const [now, setNow] = useState(() => Date.now());
  const [paletteOpen, setPaletteOpen] = useState(false);
  const [reviewLoading, setReviewLoading] = useState(false);
  const [showCorrect, setShowCorrect] = useState(false);
  // Mock exams show a "before you start" screen; the clock only starts when
  // the learner presses Start exam.
  const [examStarted, setExamStarted] = useState(false);

  // Per-question timing: time accrues to whichever question the learner is
  // currently working on, and is flushed on submission.
  const activeQuestionRef = useRef<string | null>(null);
  const activeSinceRef = useRef<number>(Date.now());
  const questionSecondsRef = useRef<Record<string, number>>({});
  const timingAttemptRef = useRef<string | null>(null);
  const autoSubmittedRef = useRef(false);

  const { data: quiz, isLoading, error, refetch } = useQuery({
    queryKey: ["quiz", params.id],
    queryFn: () => quizzes.getDetail(params.id),
    enabled: !!params.id,
    retry: 1,
  });

  const isExam = quiz?.kind === "mock_exam";

  const {
    data: attempt,
    error: attemptError,
    isLoading: attemptLoading,
    refetch: refetchAttempt,
  } = useQuery({
    queryKey: ["quiz-attempt", params.id],
    queryFn: () => quizzes.startAttempt(params.id),
    // A paper left open on the server resumes on its own (its clock is
    // already running); a fresh mock exam waits for Start exam.
    enabled: !!quiz && quiz.can_attempt && !result && (!isExam || examStarted || !!quiz.active_attempt_id),
    retry: false,
    staleTime: Infinity,
    gcTime: 0,
    refetchOnWindowFocus: false,
  });

  const submitMutation = useMutation({
    mutationFn: (payload: {
      answers: Record<string, unknown>;
      attempt_id?: string;
      question_times?: Record<string, number>;
    }) => quizzes.submit(params.id, payload),
    onSuccess: (data) => {
      setResult(data);
      queryClient.invalidateQueries({ queryKey: ["quiz", params.id] });
      queryClient.invalidateQueries({ queryKey: ["quizzes"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      if (data.passed) toast.success(`Passed! Score: ${data.score}%`);
      else toast.error(`Score: ${data.score}% — need ${quiz?.passing_score}% to pass.`);
    },
    onError: (err: unknown) => {
      const status = errorStatus(err);
      toast.error(status === 409 ? errorMessage(err) : "Submission failed. Please try again.");
      if (status === 409) {
        refetchAttempt();
        refetch();
      }
    },
  });

  useEffect(() => {
    if (!attempt || result) return;
    const id = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(id);
  }, [attempt, result]);

  useEffect(() => {
    if (!attempt || timingAttemptRef.current === attempt.attempt_id) return;
    timingAttemptRef.current = attempt.attempt_id;
    activeQuestionRef.current = quiz?.questions[0]?.id ?? null;
    activeSinceRef.current = Date.now();
    questionSecondsRef.current = {};
    autoSubmittedRef.current = false;
    setCurrentIdx(0);
  }, [attempt, quiz]);

  const secondsLeft = attempt?.expires_at
    ? Math.max(0, Math.ceil((new Date(attempt.expires_at).getTime() - now) / 1000))
    : null;
  const elapsedSeconds = attempt
    ? Math.max(0, Math.floor((now - new Date(attempt.started_at).getTime()) / 1000))
    : 0;
  const timeIsUp = secondsLeft !== null && secondsLeft <= 0;

  const flushTiming = () => {
    const previous = activeQuestionRef.current;
    if (previous) {
      questionSecondsRef.current[previous] =
        (questionSecondsRef.current[previous] ?? 0) + (Date.now() - activeSinceRef.current) / 1000;
    }
    activeSinceRef.current = Date.now();
  };

  const collectQuestionTimes = () => {
    flushTiming();
    return Object.fromEntries(
      Object.entries(questionSecondsRef.current).map(([questionId, seconds]) => [
        questionId,
        Math.max(1, Math.round(seconds)),
      ])
    );
  };

  const goToQuestion = (index: number) => {
    if (!quiz) return;
    const nextIdx = Math.max(0, Math.min(quiz.questions.length - 1, index));
    flushTiming();
    activeQuestionRef.current = quiz.questions[nextIdx]?.id ?? null;
    setCurrentIdx(nextIdx);
    setPaletteOpen(false);
    if (typeof window !== "undefined") window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const submitAnswers = () => {
    if (!attempt || submitMutation.isPending) return;
    submitMutation.mutate({
      answers,
      attempt_id: attempt.attempt_id,
      question_times: collectQuestionTimes(),
    });
  };

  // Auto-submit when the countdown hits zero so a timed attempt is graded
  // rather than silently expiring.
  useEffect(() => {
    if (!attempt?.expires_at || result || secondsLeft === null || secondsLeft > 0) return;
    if (autoSubmittedRef.current) return;
    autoSubmittedRef.current = true;
    submitMutation.mutate({
      answers,
      attempt_id: attempt.attempt_id,
      question_times: collectQuestionTimes(),
    });
    // collectQuestionTimes and submitMutation read refs/state from this render.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [secondsLeft, attempt, result]);

  if (isLoading || !quiz) {
    if (error) {
      return (
        <ErrorState
          title="Couldn't load this quiz"
          description="Check your connection and try again."
          onRetry={() => refetch()}
        />
      );
    }
    return <PageLoader label="Loading quiz..." />;
  }

  const backHref = isExam ? "/exams" : "/quizzes";
  const backLabel = isExam ? "Mock exams" : "Quizzes";

  const selectAnswer = (questionId: string, optionId: string) => {
    if (timeIsUp) return;
    if (activeQuestionRef.current !== questionId) {
      flushTiming();
      activeQuestionRef.current = questionId;
    }
    setAnswers((prev) => ({ ...prev, [questionId]: optionId }));
  };

  const toggleFlag = (questionId: string) => {
    setFlagged((prev) => {
      const next = new Set(prev);
      if (next.has(questionId)) next.delete(questionId);
      else next.add(questionId);
      return next;
    });
  };

  const answeredCount = quiz.questions.filter((q) => !!answers[q.id]).length;
  const allAnswered = answeredCount === quiz.questions.length;

  const handleRetake = () => {
    setResult(null);
    setAnswers({});
    setFlagged(new Set());
    setCurrentIdx(0);
    setShowCorrect(false);
    setPaletteOpen(false);
    questionSecondsRef.current = {};
    activeQuestionRef.current = null;
    activeSinceRef.current = Date.now();
    autoSubmittedRef.current = false;
    timingAttemptRef.current = null;
    queryClient.removeQueries({ queryKey: ["quiz-attempt", params.id] });
    if (isExam) {
      // Retaking a mock paper goes back to the before-you-start screen, so
      // the next attempt's clock starts on Start exam, not on this click.
      setExamStarted(false);
    }
    refetch();
  };

  const handleReviewLast = async () => {
    setReviewLoading(true);
    try {
      setResult(await quizzes.getResults(params.id));
    } catch {
      toast.error("Couldn't load your last attempt.");
    } finally {
      setReviewLoading(false);
    }
  };

  const topBar = (
    <header className="sticky top-0 z-30 flex h-14 flex-shrink-0 items-center gap-2 border-b border-border bg-surface px-3 sm:px-4">
      <Link
        href={backHref}
        className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
        aria-label={`Back to ${backLabel.toLowerCase()}`}
        title={`Back to ${backLabel.toLowerCase()}`}
      >
        <ChevronLeft className="h-5 w-5" aria-hidden="true" />
      </Link>
      <div className="min-w-0 flex-1">
        <p className="truncate text-sm font-medium text-ink">{quiz.title}</p>
        <p className="truncate text-[11px] text-ink-tertiary">
          {isExam ? "Mock exam" : "Quiz"} · pass {quiz.passing_score}%
        </p>
      </div>
    </header>
  );

  // ── Results view ────────────────────────────────────────────────
  if (result) {
    const attemptsLeft = result.attempts_remaining;
    const feedback = result.feedback ?? [];
    const wrong = feedback.filter((item) => !item.correct);
    const right = feedback.filter((item) => item.correct);

    return (
      <div className="min-h-[100dvh] bg-surface-secondary dark:bg-night-600">
        {topBar}
        <main className="mx-auto w-full max-w-3xl space-y-6 px-4 py-8 sm:px-6">
          <Card padding="lg" className="relative overflow-hidden text-center">
            <span
              className={cn(
                "mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl",
                result.passed
                  ? "bg-emerald-500/10 text-emerald-600 dark:text-emerald-400"
                  : "bg-amber-500/10 text-amber-700 dark:text-amber-400"
              )}
              aria-hidden="true"
            >
              {result.passed ? <Trophy className="h-7 w-7" /> : <RotateCcw className="h-7 w-7" />}
            </span>
            <h1 className="font-display text-3xl font-medium tracking-tight text-ink">
              {result.passed ? "You passed" : "Not quite yet"}
            </h1>
            <p className="mt-1 text-sm text-ink-secondary">{quiz.title}</p>

            <div className="mt-6 flex flex-wrap items-end justify-center gap-x-10 gap-y-4">
              <div>
                <p className={cn("font-display text-5xl font-medium leading-none tabular-nums", result.passed ? "text-emerald-700 dark:text-emerald-400" : "text-coral-700 dark:text-coral-400")}>
                  {result.score}%
                </p>
                <p className="mt-1.5 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Score</p>
              </div>
              <div>
                <p className="font-display text-2xl font-medium leading-none text-ink tabular-nums">
                  {result.correct_answers}/{result.total_questions}
                </p>
                <p className="mt-1.5 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Correct</p>
              </div>
              <div>
                <p className="font-display text-2xl font-medium leading-none text-ink tabular-nums">+{result.xp_earned}</p>
                <p className="mt-1.5 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">XP earned</p>
              </div>
              <div>
                <p className="font-display text-2xl font-medium leading-none text-ink tabular-nums">{formatClock(result.duration_seconds)}</p>
                <p className="mt-1.5 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Time</p>
              </div>
            </div>

            <p className="mt-5 text-xs text-ink-tertiary">
              Attempt {result.attempt_number}
              {quiz.max_attempts ? ` of ${quiz.max_attempts}` : ""} · Best {result.best_score}%
              {attemptsLeft === 0 ? " · no attempts left" : ""}
            </p>
            {result.xp_earned === 0 && (
              <p className="mx-auto mt-1 max-w-md text-xs text-ink-tertiary">
                No new XP this time. Retakes award XP when you beat your best score.
              </p>
            )}
            {result.weakest_chapter && (
              <p
                className="mx-auto mt-4 max-w-lg text-sm text-ink-secondary"
                data-testid="weakest-chapter-summary"
              >
                Your weakest chapter:{" "}
                <strong className="font-semibold text-ink">{result.weakest_chapter.chapter_title}</strong>, accuracy{" "}
                <strong className="font-semibold text-ink">
                  {Number.isInteger(result.weakest_chapter.accuracy)
                    ? result.weakest_chapter.accuracy
                    : result.weakest_chapter.accuracy.toFixed(1)}
                  %
                </strong>{" "}
                ({result.weakest_chapter.correct} of {result.weakest_chapter.total} correct).{" "}
                <Link
                  href={result.weakest_chapter.practice_href}
                  data-testid="weakest-chapter-practice"
                  className="font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400"
                >
                  Practise this chapter
                </Link>
              </p>
            )}

            <div className="mt-7 flex flex-wrap items-center justify-center gap-2.5">
              <Button
                variant="outline"
                onClick={handleRetake}
                disabled={attemptsLeft === 0}
                title={attemptsLeft === 0 ? "You have used every attempt for this quiz." : undefined}
                leftIcon={<RotateCcw className="h-4 w-4" />}
              >
                {attemptsLeft === 0 ? "No attempts left" : "Retake quiz"}
              </Button>
              {wrong.length > 0 ? (
                <Link
                  href="/practice"
                  className="inline-flex h-10 items-center justify-center gap-2 rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600 active:scale-[0.98]"
                >
                  Practice what you missed <ArrowRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              ) : (
                <Button onClick={() => router.push(backHref)} rightIcon={<ArrowRight className="h-4 w-4" />}>
                  Back to {backLabel.toLowerCase()}
                </Button>
              )}
            </div>
            {wrong.length > 0 && (
              <button
                type="button"
                onClick={() => router.push(backHref)}
                className="mt-4 text-sm font-medium text-ink-secondary underline decoration-border underline-offset-4 hover:text-ink"
              >
                Back to {backLabel.toLowerCase()}
              </button>
            )}
          </Card>

          {feedback.length > 0 && (
            <section aria-labelledby="review-heading" className="space-y-3">
              <div className="flex flex-wrap items-end justify-between gap-2">
                <div>
                  <h2 id="review-heading" className="font-display text-2xl font-medium tracking-tight text-ink">
                    Review your answers
                  </h2>
                  <p className="mt-1 text-sm text-ink-secondary">
                    {right.length} correct · {wrong.length} to review
                  </p>
                </div>
              </div>

              {/* Missed questions first */}
              {wrong.map((item, index) => {
                const question = quiz.questions.find((q) => q.id === item.question_id);
                const correctOptions = (question?.options ?? []).filter((option) => item.correct_option_ids.includes(option.id));
                const spent = result.question_times?.[item.question_id];
                return (
                  <Card key={item.question_id} padding="md" className="border-red-500/25 dark:border-red-500/25">
                    <div className="flex items-start gap-3">
                      <span className="mt-0.5 flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-red-500/10 text-xs font-semibold text-red-700 dark:text-red-400">
                        {index + 1}
                      </span>
                      <div className="min-w-0 flex-1 space-y-2">
                        <div className="flex items-start justify-between gap-3">
                          <p className="text-[15px] font-medium leading-relaxed text-ink">{item.question}</p>
                          {typeof spent === "number" && (
                            <span className="flex flex-shrink-0 items-center gap-1 whitespace-nowrap text-[11px] text-ink-tertiary" title="Time spent on this question">
                              <Clock className="h-3 w-3" aria-hidden="true" /> {formatSpent(spent)}
                            </span>
                          )}
                        </div>
                        {correctOptions.length > 0 && (
                          <p className="text-sm text-emerald-800 dark:text-emerald-300">
                            <span className="font-medium">Correct answer:</span> {correctOptions.map((option) => option.content).join(", ")}
                          </p>
                        )}
                        {item.selected_option_ids.length === 0 && (
                          <p className="text-xs text-ink-tertiary">You left this question unanswered.</p>
                        )}
                        {item.explanation && (
                          <p className="text-sm leading-relaxed text-ink-secondary">{item.explanation}</p>
                        )}
                        {item.chapter_href && (
                          <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5 pt-1">
                            <Link
                              href={item.chapter_href}
                              data-testid="wrong-answer-chapter-link"
                              className="inline-flex h-9 items-center gap-1.5 rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-night-500"
                            >
                              <BookOpen className="h-4 w-4" aria-hidden="true" />
                              Study this chapter now
                            </Link>
                            {item.chapter_title && (
                              <span className="text-xs text-ink-tertiary">{item.chapter_title}</span>
                            )}
                          </div>
                        )}
                      </div>
                    </div>
                  </Card>
                );
              })}

              {right.length > 0 && (
                <div className="rounded-2xl border border-border bg-surface">
                  <button
                    type="button"
                    onClick={() => setShowCorrect((v) => !v)}
                    aria-expanded={showCorrect}
                    className="flex w-full items-center justify-between gap-3 px-5 py-4 text-left"
                  >
                    <span className="flex items-center gap-2 text-sm font-medium text-ink">
                      <CheckCircle className="h-4 w-4 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                      {right.length} correct {right.length === 1 ? "answer" : "answers"}
                    </span>
                    <span className="text-xs font-medium text-coral-700 dark:text-coral-400">
                      {showCorrect ? "Hide" : "Show"}
                    </span>
                  </button>
                  {showCorrect && (
                    <div className="space-y-4 border-t border-border px-5 py-4">
                      {right.map((item) => {
                        const question = quiz.questions.find((q) => q.id === item.question_id);
                        const correctOptions = (question?.options ?? []).filter((option) => item.correct_option_ids.includes(option.id));
                        const spent = result.question_times?.[item.question_id];
                        return (
                          <div key={item.question_id} className="flex items-start gap-3">
                            <CheckCircle className="mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                            <div className="min-w-0 flex-1 space-y-1">
                              <p className="text-sm font-medium leading-relaxed text-ink">{item.question}</p>
                              {correctOptions.length > 0 && (
                                <p className="text-sm text-ink-secondary">{correctOptions.map((option) => option.content).join(", ")}</p>
                              )}
                              {item.explanation && (
                                <p className="text-sm leading-relaxed text-ink-secondary">{item.explanation}</p>
                              )}
                              {typeof spent === "number" && (
                                <p className="text-[11px] text-ink-tertiary">Time: {formatSpent(spent)}</p>
                              )}
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  )}
                </div>
              )}
            </section>
          )}
        </main>
      </div>
    );
  }

  // ── Before you start (mock exams) ──────────────────────────────
  if (isExam && quiz.can_attempt && !result && !examStarted && !quiz.active_attempt_id) {
    const chapters = quiz.blueprint?.syllabus ?? [];
    const attemptsLeft = quiz.attempts_remaining;
    const attemptsLabel =
      attemptsLeft === null
        ? "Unlimited"
        : `${attemptsLeft} of ${quiz.max_attempts ?? attemptsLeft} ${(quiz.max_attempts ?? attemptsLeft) === 1 ? "attempt" : "attempts"} left`;
    return (
      <div className="min-h-[100dvh] bg-surface-secondary dark:bg-night-600">
        {topBar}
        <main className="mx-auto w-full max-w-3xl space-y-6 px-4 py-8 sm:px-6">
          <Card padding="lg" className="space-y-6">
            <div>
              <p className="text-xs font-semibold uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
                Mock exam{quiz.course_title ? ` · ${quiz.course_title}` : ""}
              </p>
              <h1 className="mt-1.5 font-display text-2xl font-medium tracking-tight text-ink sm:text-3xl">
                {quiz.title}
              </h1>
              {quiz.description && (
                <p className="mt-2 text-sm leading-relaxed text-ink-secondary">{quiz.description}</p>
              )}
            </div>

            <dl className="grid grid-cols-2 gap-x-6 gap-y-4 border-y border-border py-4 sm:grid-cols-4">
              <div>
                <dt className="text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Time</dt>
                <dd className="mt-1 flex items-center gap-1.5 text-lg font-medium tabular-nums text-ink">
                  <Timer className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                  {quiz.time_limit_minutes ? `${quiz.time_limit_minutes} min` : "Untimed"}
                </dd>
              </div>
              <div>
                <dt className="text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Questions</dt>
                <dd className="mt-1 text-lg font-medium tabular-nums text-ink">{quiz.questions.length}</dd>
              </div>
              <div>
                <dt className="text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Pass mark</dt>
                <dd className="mt-1 text-lg font-medium tabular-nums text-ink">{quiz.passing_score}%</dd>
              </div>
              <div>
                <dt className="text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">Attempts</dt>
                <dd className="mt-1 text-lg font-medium tabular-nums text-ink">{attemptsLabel}</dd>
                {quiz.best_score > 0 && (
                  <dd className="mt-0.5 text-xs text-ink-tertiary">Best so far {quiz.best_score}%</dd>
                )}
              </div>
            </dl>

            {chapters.length > 0 && (
              <section aria-labelledby="exam-chapters">
                <h2 id="exam-chapters" className="flex items-center gap-2 font-display text-lg font-medium text-ink">
                  <BookOpen className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                  Chapters in this paper
                </h2>
                <ul className="mt-3 flex flex-wrap gap-2">
                  {chapters.map((chapter) => (
                    <li
                      key={chapter}
                      className="rounded-full bg-surface-secondary px-3 py-1 text-xs text-ink-secondary dark:bg-white/[0.04]"
                    >
                      {chapter}
                    </li>
                  ))}
                </ul>
              </section>
            )}

            <section aria-labelledby="exam-before-start">
              <h2 id="exam-before-start" className="font-display text-lg font-medium text-ink">Before you start</h2>
              <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
                {quiz.instructions ||
                  "The clock starts when you press Start exam. The paper submits automatically when time runs out, and you can review every answer afterwards."}
              </p>
            </section>

            <div className="flex flex-col-reverse gap-3 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-xs text-ink-tertiary">The timer starts when you press Start exam.</p>
              <div className="flex flex-wrap items-center gap-2.5">
                <Link href="/exams">
                  <Button variant="outline" size="md">Back to mock exams</Button>
                </Link>
                <Button onClick={() => setExamStarted(true)} leftIcon={<Play className="h-4 w-4" />}>
                  Start exam now
                </Button>
              </div>
            </div>
          </Card>
        </main>
      </div>
    );
  }

  // ── No attempts left ────────────────────────────────────────────
  if (!quiz.can_attempt || errorStatus(attemptError) === 409) {
    return (
      <div className="min-h-[100dvh] bg-surface-secondary dark:bg-night-600">
        {topBar}
        <main className="mx-auto w-full max-w-2xl px-4 py-10 sm:px-6">
          <Card padding="lg" className="space-y-4 text-center">
            <span className="mx-auto flex h-14 w-14 items-center justify-center rounded-2xl bg-surface-tertiary text-ink-tertiary" aria-hidden="true">
              <Lock className="h-7 w-7" />
            </span>
            <div>
              <h1 className="font-display text-2xl font-medium text-ink">No attempts left</h1>
              <p className="mt-1 text-sm text-ink-secondary">{quiz.title}</p>
            </div>
            <p className="mx-auto max-w-md text-sm text-ink-secondary">
              You have used all {quiz.max_attempts ?? quiz.attempts_used} attempts for this quiz.
              {quiz.best_score > 0 && ` Your best score is ${quiz.best_score}%.`}
            </p>
            <div className="flex flex-wrap justify-center gap-2.5 pt-2">
              <Button variant="outline" onClick={handleReviewLast} loading={reviewLoading} leftIcon={<RotateCcw className="h-4 w-4" />}>
                Review last attempt
              </Button>
              <Button onClick={() => router.push(backHref)}>Back to {backLabel.toLowerCase()}</Button>
            </div>
          </Card>
        </main>
      </div>
    );
  }

  if (attemptLoading || !attempt) {
    if (attemptError) {
      return (
        <ErrorState
          title="Couldn't start this attempt"
          description={errorMessage(attemptError)}
          onRetry={() => refetchAttempt()}
        />
      );
    }
    return <PageLoader label="Starting attempt..." />;
  }

  // ── Exam mode ───────────────────────────────────────────────────
  const currentQuestion = quiz.questions[Math.min(currentIdx, quiz.questions.length - 1)];
  const isFirst = currentIdx === 0;
  const isLast = currentIdx >= quiz.questions.length - 1;
  const currentSelected = answers[currentQuestion.id];

  const palette = (
    <div className="rounded-2xl border border-border bg-surface p-4">
      <div className="mb-3 flex items-center justify-between gap-2">
        <p className="text-sm font-medium text-ink">Questions</p>
        <span className="text-xs tabular-nums text-ink-tertiary">{answeredCount} of {quiz.questions.length} answered</span>
      </div>
      <div className="grid grid-cols-6 gap-1.5">
        {quiz.questions.map((q, i) => {
          const answered = !!answers[q.id];
          const isFlagged = flagged.has(q.id);
          const isCurrent = i === currentIdx;
          return (
            <button
              key={q.id}
              type="button"
              onClick={() => goToQuestion(i)}
              aria-label={`Question ${i + 1}${answered ? ", answered" : ", not answered"}${isFlagged ? ", flagged" : ""}`}
              aria-current={isCurrent ? "true" : undefined}
              className={cn(
                "relative flex h-9 items-center justify-center rounded-lg text-sm font-medium tabular-nums transition-colors",
                answered
                  ? "bg-coral-500 text-on-coral hover:bg-coral-600"
                  : "bg-surface-secondary text-ink-secondary ring-1 ring-inset ring-border hover:bg-coral-500/10 hover:text-ink hover:ring-coral-300 dark:bg-white/[0.04] dark:hover:bg-white/[0.04] dark:hover:ring-border",
                isFlagged && !answered && "ring-amber-400 text-amber-700 dark:text-amber-300",
                isCurrent && "ring-2 ring-ink ring-offset-2 ring-offset-surface dark:ring-white"
              )}
            >
              {i + 1}
              {isFlagged && (
                <span className="absolute -right-0.5 -top-0.5 h-2.5 w-2.5 rounded-full bg-amber-400 ring-2 ring-surface" aria-hidden="true" />
              )}
            </button>
          );
        })}
      </div>
      <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1.5 text-[11px] text-ink-tertiary">
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm bg-coral-500" aria-hidden="true" /> Answered</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-full bg-amber-400" aria-hidden="true" /> Flagged</span>
        <span className="flex items-center gap-1.5"><span className="h-2.5 w-2.5 rounded-sm ring-1 ring-inset ring-border" aria-hidden="true" /> To do</span>
      </div>
    </div>
  );

  return (
    <div className="flex min-h-[100dvh] flex-col bg-surface-secondary dark:bg-night-600">
      {topBar}
      <div className="mx-auto flex w-full max-w-5xl flex-1 flex-col px-4 pb-40 pt-5 sm:px-6 lg:pb-32">
        {timeIsUp && (
          <p className="mb-4 flex items-center gap-2 rounded-xl border border-red-500/25 bg-red-500/[0.07] px-4 py-2.5 text-sm text-red-800 dark:text-red-300" role="status">
            <Timer className="h-4 w-4" aria-hidden="true" /> Time is up. Submitting your answers now.
          </p>
        )}

        <div className="grid gap-6 lg:grid-cols-[minmax(0,1fr)_260px]">
          <section className="min-w-0">
            {/* Exam header line */}
            <div className="mb-4 flex flex-wrap items-center gap-x-4 gap-y-1 text-sm text-ink-secondary">
              <span className="flex items-center gap-1.5">
                <Timer className="h-4 w-4 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                {secondsLeft !== null ? (
                  <strong className={cn("font-semibold tabular-nums", secondsLeft <= 60 ? "text-red-700 dark:text-red-400" : "text-ink")}>
                    {formatClock(secondsLeft)} left
                  </strong>
                ) : (
                  <span className="tabular-nums">{formatClock(elapsedSeconds)} elapsed</span>
                )}
              </span>
              <span className="text-ink-tertiary">
                Attempt {attempt.attempts_used + 1}{attempt.max_attempts ? ` of ${attempt.max_attempts}` : ""}
              </span>
              {attempt.best_score > 0 && <span className="text-ink-tertiary">Best so far {attempt.best_score}%</span>}
              <button
                type="button"
                onClick={() => setPaletteOpen((v) => !v)}
                aria-expanded={paletteOpen}
                className="ml-auto inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium text-ink-secondary ring-1 ring-inset ring-border lg:hidden"
              >
                <LayoutGrid className="h-3.5 w-3.5" aria-hidden="true" /> Questions
              </button>
            </div>

            {paletteOpen && <div className="mb-4 lg:hidden">{palette}</div>}

            {/* Question card */}
            <Card padding="md" className="min-h-[320px]">
              <div data-quiz-question={currentQuestion.id}>
                <div className="mb-4 flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
                      Question {currentIdx + 1} of {quiz.questions.length}
                    </p>
                    <p className="mt-1 text-xs text-ink-tertiary">
                      {currentQuestion.points} {currentQuestion.points === 1 ? "mark" : "marks"} · choose one answer
                    </p>
                  </div>
                  <button
                    type="button"
                    onClick={() => toggleFlag(currentQuestion.id)}
                    aria-pressed={flagged.has(currentQuestion.id)}
                    className={cn(
                      "inline-flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-medium transition-colors",
                      flagged.has(currentQuestion.id)
                        ? "bg-amber-500/15 text-amber-800 dark:text-amber-300"
                        : "text-ink-secondary ring-1 ring-inset ring-border hover:bg-surface-tertiary hover:text-ink hover:ring-border-light dark:hover:bg-transparent dark:hover:ring-border"
                    )}
                  >
                    <Flag className={cn("h-3.5 w-3.5", flagged.has(currentQuestion.id) && "fill-current")} aria-hidden="true" />
                    {flagged.has(currentQuestion.id) ? "Flagged" : "Flag for later"}
                  </button>
                </div>

                <p className="text-[17px] font-medium leading-relaxed text-ink sm:text-lg">{currentQuestion.content}</p>

                <div className="mt-5 space-y-2.5">
                  {currentQuestion.options.map((opt, optIdx) => {
                    const selected = currentSelected === opt.id;
                    return (
                      <button
                        key={opt.id}
                        type="button"
                        data-quiz-option
                        onClick={() => selectAnswer(currentQuestion.id, opt.id)}
                        disabled={timeIsUp}
                        aria-pressed={selected}
                        className={cn(
                          "flex w-full items-center gap-3 rounded-2xl border px-4 py-3.5 text-left text-[15px] leading-relaxed transition-colors disabled:cursor-not-allowed disabled:opacity-60",
                          selected
                            ? "border-coral-500 bg-coral-500/[0.07] font-medium text-ink ring-1 ring-coral-500"
                            : "border-border text-ink-secondary hover:border-coral-300 hover:bg-surface-secondary/60 hover:text-ink dark:hover:border-coral-500/40"
                        )}
                      >
                        <span
                          className={cn(
                            "flex h-7 w-7 flex-shrink-0 items-center justify-center rounded-lg text-xs font-semibold",
                            selected
                              ? "bg-coral-500 text-on-coral"
                              : "bg-surface-secondary text-ink-tertiary ring-1 ring-inset ring-border"
                          )}
                          aria-hidden="true"
                        >
                          {LETTERS[optIdx] ?? optIdx + 1}
                        </span>
                        <span className="min-w-0 flex-1 break-words">{opt.content}</span>
                      </button>
                    );
                  })}
                </div>
              </div>
            </Card>
          </section>

          {/* Palette (desktop) */}
          <aside className="hidden lg:block">
            <div className="sticky top-20">{palette}</div>
          </aside>
        </div>
      </div>

      {/* Bottom action bar */}
      <div className="fixed inset-x-0 bottom-0 z-30 border-t border-border bg-surface/95 pb-[env(safe-area-inset-bottom)] backdrop-blur-xl">
        <div className="mx-auto max-w-5xl px-4 py-3 sm:px-6">
          <div className="mb-2 flex items-center gap-3 sm:hidden">
            <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
              <div className="h-full rounded-full bg-coral-500 transition-all" style={{ width: `${Math.round((answeredCount / quiz.questions.length) * 100)}%` }} />
            </div>
            <span className="flex-shrink-0 text-xs tabular-nums text-ink-tertiary">
              {answeredCount}/{quiz.questions.length} answered
            </span>
          </div>
          <div className="flex items-center gap-2">
            <div className="hidden flex-1 items-center gap-3 sm:flex">
              <div className="h-1.5 max-w-[220px] flex-1 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
                <div className="h-full rounded-full bg-coral-500 transition-all" style={{ width: `${Math.round((answeredCount / quiz.questions.length) * 100)}%` }} />
              </div>
              <span className="flex-shrink-0 text-xs tabular-nums text-ink-tertiary">
                {answeredCount} of {quiz.questions.length} answered
              </span>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={() => goToQuestion(currentIdx - 1)}
              disabled={isFirst}
              leftIcon={<ChevronLeft className="h-4 w-4" />}
              aria-label="Previous question"
            >
              <span className="hidden sm:inline">Previous</span>
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => goToQuestion(currentIdx + 1)}
              disabled={isLast}
              rightIcon={<ChevronRight className="h-4 w-4" />}
              aria-label="Next question"
            >
              <span className="hidden sm:inline">Next</span>
            </Button>
            <Button
              size="sm"
              onClick={submitAnswers}
              loading={submitMutation.isPending}
              disabled={(!allAnswered && !timeIsUp) || submitMutation.isPending}
              title={!allAnswered && !timeIsUp ? "Answer every question to submit, or use Flag to come back" : undefined}
            >
              Submit Quiz
            </Button>
          </div>
        </div>
      </div>
    </div>
  );
}
