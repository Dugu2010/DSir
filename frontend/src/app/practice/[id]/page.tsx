"use client";

import { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Badge, Button } from "@/components/ui";
import { PageLoader, ErrorState } from "@/components/ui/States";
import Sandbox from "@/components/Sandbox";
import { api } from "@/lib/api";
import { runPythonTests } from "@/lib/browserPython";
import {
  ChevronLeft, CheckCircle, XCircle, Lightbulb, Clock, Zap, Send, Sparkles,
  Calculator, PenLine, Code2, RotateCcw, ArrowRight, BookOpen,
} from "lucide-react";
import { cn, exerciseTypeLabel, isNumericExercise, isShortAnswerExercise } from "@/lib/utils";
import toast from "react-hot-toast";

export default function ExercisePage() {
  const params = useParams<{ id: string }>();
  const queryClient = useQueryClient();
  const [code, setCode] = useState("");
  const [answer, setAnswer] = useState("");
  const [showHints, setShowHints] = useState<number[]>([]);
  const [result, setResult] = useState<any>(null);
  const [freePractice, setFreePractice] = useState(false);
  const [solution, setSolution] = useState<string | null>(null);
  const answerRef = useRef<HTMLTextAreaElement>(null);
  const resultRef = useRef<HTMLDivElement>(null);

  const { data: exercise, isLoading, error, refetch } = useQuery({
    queryKey: ["exercise", params.id],
    queryFn: () => api.get<any>(`/practice/exercises/${params.id}`),
    enabled: !!params.id,
    retry: 1,
  });

  // Numeric (Accountancy, Business, Economics) and short-answer (English)
  // exercises are graded from a typed answer, not executed code.
  const shortAnswer = isShortAnswerExercise(exercise);
  const numeric = isNumericExercise(exercise?.language, exercise?.exercise_type);
  const typed = numeric || shortAnswer;

  const submitMutation = useMutation({
    mutationFn: async () => {
      if (typed) {
        return api.post<any>(`/practice/exercises/${params.id}/submit`, { answer, language: exercise.language });
      }
      const browserResult = await runPythonTests(code, exercise.test_code || "");
      return api.post<any>(`/practice/exercises/${params.id}/submit`, {
        code,
        language: "python",
        client_result: browserResult,
      });
    },
    onSuccess: (data) => {
      setResult(data);
      // Drop any older attempt's toast so a retry never shows "Failed" and
      // "Passed" at the same time.
      toast.dismiss();
      if (data.status === "passed") toast.success(`Passed! ${data.score}%`);
      else toast.error(`Failed — ${data.score}%. Check the explanation below.`);
      // A graded attempt can clear a due mistake and always moves the topic's
      // mastery, so refresh the queue and the skill matrix everywhere.
      queryClient.invalidateQueries({ queryKey: ["mistakes", "due"] });
      queryClient.invalidateQueries({ queryKey: ["knowledge"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
    onError: (e: any) => toast.error(e?.message || "Could not submit. Please try again."),
  });

  const revealSolution = async () => {
    try {
      const data = await api.get<{ solution_code: string }>(`/practice/exercises/${params.id}/solution`);
      setSolution(data.solution_code);
    } catch (e: any) {
      toast.error(e?.message || "Submit an attempt before revealing the reference answer.");
    }
  };

  useEffect(() => {
    if (typed) setAnswer(exercise?.starter_code || "");
    else if (exercise?.starter_code) setCode(exercise.starter_code);
  }, [exercise, typed]);

  useEffect(() => {
    if (result) {
      // Bring the feedback into view on small screens.
      const timer = setTimeout(() => resultRef.current?.scrollIntoView({ behavior: "smooth", block: "nearest" }), 80);
      return () => clearTimeout(timer);
    }
  }, [result]);

  if (isLoading) return <PageLoader label="Loading exercise..." />;
  if (error || !exercise) {
    return (
      <ErrorState
        title="Couldn't load this exercise"
        description="Check your connection and try again."
        onRetry={() => refetch()}
        className="min-h-[60vh]"
      />
    );
  }

  const unit = exercise.answer_format?.unit || "";
  const answerLabel = exercise.answer_format?.label || "Your answer";
  const shortResult =
    shortAnswer && result?.test_results?.verification_mode === "short_answer" ? result.test_results : null;
  const passed = result?.status === "passed";
  const typeLabel = shortAnswer
    ? "Short Answer"
    : numeric
      ? "Numerical Problem"
      : exerciseTypeLabel[exercise.exercise_type] || "Practice";

  const retry = () => {
    setResult(null);
    setSolution(null);
    toast.dismiss();
    if (typed) {
      answerRef.current?.focus();
    }
  };

  const submitButton = !freePractice && (
    <Button
      size="lg"
      onClick={() => submitMutation.mutate()}
      loading={submitMutation.isPending}
      leftIcon={!submitMutation.isPending ? <Send className="h-4 w-4" /> : undefined}
      aria-label={shortAnswer ? "Submit answer" : "Submit solution"}
      className="w-full sm:w-auto"
    >
      {shortAnswer ? "Check answer" : numeric ? "Check answer" : "Check solution"}
    </Button>
  );

  return (
    <div className="flex min-h-[100dvh] flex-col bg-surface-secondary dark:bg-night-600 lg:h-[100dvh] lg:overflow-hidden">
      {/* ── Top bar ─────────────────────────────────────────────────── */}
      <header className="flex h-14 flex-shrink-0 items-center gap-2 border-b border-border bg-surface px-3 sm:px-4">
        <Link
          href="/practice"
          className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
          aria-label="Back to practice"
          title="Back to practice"
        >
          <ChevronLeft className="h-5 w-5" aria-hidden="true" />
        </Link>
        <div className="flex min-w-0 flex-1 items-center gap-2">
          <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
            {shortAnswer ? <PenLine className="h-4 w-4" /> : numeric ? <Calculator className="h-4 w-4" /> : <Code2 className="h-4 w-4" />}
          </span>
          <p className="truncate text-sm font-medium text-ink">{exercise.title}</p>
        </div>
        <Badge variant="coral" size="sm" className="hidden sm:inline-flex">{typeLabel}</Badge>
        <Badge
          size="sm"
          className="hidden sm:inline-flex"
          variant={exercise.difficulty === "easy" ? "success" : exercise.difficulty === "medium" ? "warning" : "danger"}
        >
          {exercise.difficulty}
        </Badge>
        {!typed && (
          <Button
            size="sm"
            variant={freePractice ? "secondary" : "outline"}
            onClick={() => {
              setFreePractice(!freePractice);
              setResult(null);
              setSolution(null);
            }}
            leftIcon={<Sparkles className="h-3.5 w-3.5" />}
            aria-label={freePractice ? "Back to exercise" : "Free practice"}
            title={freePractice ? "Back to exercise" : "Free practice"}
          >
            <span className="hidden sm:inline">{freePractice ? "Back to exercise" : "Free practice"}</span>
          </Button>
        )}
      </header>

      <div className="flex min-h-0 flex-1 flex-col lg:flex-row">
        {/* ── Question pane ─────────────────────────────────────────── */}
        <section
          aria-label="Question"
          className="w-full flex-shrink-0 overflow-y-auto border-b border-border bg-surface px-5 py-6 sm:px-8 sm:py-8 lg:w-[46%] lg:border-b-0 lg:border-r"
        >
          <div className="mx-auto max-w-xl lg:mx-0 lg:ml-auto lg:pr-4">
            <p className="text-xs font-medium uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
              {typeLabel}
            </p>
            <h1 className="mt-2 font-display text-2xl font-medium leading-[1.18] tracking-tight text-ink sm:text-3xl">
              {exercise.title}
            </h1>
            <p className="mt-3 text-[15px] leading-relaxed text-ink-secondary">{exercise.description}</p>

            <div className="mt-6 rounded-2xl bg-surface-secondary p-5 dark:bg-white/[0.04]">
              <h2 className="text-xs font-semibold uppercase tracking-[0.14em] text-ink-tertiary">Instructions</h2>
              <p className="mt-2 whitespace-pre-wrap text-[15px] leading-relaxed text-ink">{exercise.instructions}</p>
            </div>

            <div className="mt-5 flex flex-wrap items-center gap-x-5 gap-y-1 text-xs text-ink-tertiary">
              {exercise.estimated_duration_minutes && (
                <span className="flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5" aria-hidden="true" /> About {exercise.estimated_duration_minutes} min
                </span>
              )}
              {exercise.points && (
                <span className="flex items-center gap-1.5">
                  <Zap className="h-3.5 w-3.5 text-amber-500" aria-hidden="true" /> {exercise.points} XP
                </span>
              )}
            </div>

            {exercise.hints?.length > 0 && (
              <div className="mt-6">
                <h2 className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.14em] text-ink-tertiary">
                  <Lightbulb className="h-4 w-4 text-amber-500" aria-hidden="true" /> Hints
                </h2>
                <div className="mt-3 space-y-2">
                  {exercise.hints.map((hint: any, i: number) =>
                    !showHints.includes(i) ? (
                      <button
                        key={i}
                        type="button"
                        onClick={() => setShowHints([...showHints, i])}
                        className="flex w-full items-center justify-between gap-3 rounded-xl border border-border px-4 py-3 text-left text-sm text-ink-secondary transition-colors hover:border-amber-400/60 hover:text-ink"
                      >
                        <span className="flex items-center gap-2">
                          <Lightbulb className="h-4 w-4 text-amber-500" aria-hidden="true" />
                          Show hint {i + 1}
                        </span>
                        {hint.cost_percentage > 0 && (
                          <span className="flex-shrink-0 text-[11px] text-amber-700 dark:text-amber-400">
                            -{hint.cost_percentage}% score
                          </span>
                        )}
                      </button>
                    ) : (
                      <div key={i} className="rounded-xl border border-amber-500/25 bg-amber-50/70 px-4 py-3 dark:bg-amber-500/[0.07]">
                        <p className="text-xs font-semibold uppercase tracking-[0.12em] text-amber-700 dark:text-amber-400">
                          Hint {i + 1}
                        </p>
                        <p className="mt-1 text-sm leading-relaxed text-ink">{hint.content}</p>
                      </div>
                    )
                  )}
                </div>
              </div>
            )}
          </div>
        </section>

        {/* ── Answer pane ───────────────────────────────────────────── */}
        <section
          aria-label="Your answer"
          className={cn(
            "flex min-h-0 min-w-0 flex-1 flex-col",
            typed ? "bg-surface-secondary dark:bg-night-600" : "bg-night-600"
          )}
        >
          <div className="flex-1 overflow-y-auto">
            <div className="mx-auto w-full max-w-2xl px-5 py-6 sm:px-8 sm:py-8">
              {typed ? (
                <>
                  <label
                    htmlFor="typed-answer"
                    className="mb-2 block text-sm font-medium text-ink"
                  >
                    {shortAnswer ? "Your written answer" : answerLabel}
                    {numeric && unit ? <span className="font-normal text-ink-tertiary"> (in {unit})</span> : null}
                  </label>
                  <textarea
                    id="typed-answer"
                    ref={answerRef}
                    value={answer}
                    onChange={(e) => setAnswer(e.target.value)}
                    spellCheck={shortAnswer}
                    className={cn(
                      "w-full rounded-2xl border border-border bg-surface p-4 text-[15px] leading-relaxed text-ink shadow-none outline-none transition focus:border-coral-600 focus:ring-2 focus:ring-coral-600 dark:focus:border-coral-400 dark:focus:ring-coral-500/30",
                      shortAnswer ? "min-h-[220px] font-sans" : "min-h-[220px] font-mono text-sm"
                    )}
                    placeholder={
                      shortAnswer
                        ? "Write your answer in full sentences.\nInclude the key terms or phrases the question asks for.\n\nYou can retry as many times as you like."
                        : "Show your working line by line.\nEnd with the final figure, for example:\n\nTotal of trial balance = 5,00,000"
                    }
                  />
                  <p className="mt-2.5 text-xs leading-relaxed text-ink-tertiary">
                    {shortAnswer
                      ? "Graded on key terms and phrases, not exact wording. Capitalisation, punctuation and the order of your points do not matter. You get partial credit for each key term you include."
                      : "The last number in your answer is graded. Currency signs, commas and spaces are ignored."}
                  </p>
                </>
              ) : (
                <div>
                  <p className="mb-2 text-sm font-medium text-ink">
                    {freePractice ? "Free Python practice" : "Your code"}
                  </p>
                  <div className="overflow-hidden rounded-2xl border border-white/10">
                    <Sandbox
                      key={freePractice ? "free" : "exercise"}
                      language="python"
                      showStdin={false}
                      initialCode={
                        freePractice
                          ? "# Try anything here!\nprint(\"Hello, DSir!\")\n"
                          : exercise.starter_code || "# Write your solution here\n"
                      }
                      height="420px"
                      onChange={setCode}
                    />
                  </div>
                </div>
              )}

              {!freePractice && (
                <div className="mt-5 flex flex-wrap items-center justify-between gap-3">
                  <p className="text-xs text-ink-tertiary">
                    {shortAnswer || numeric
                      ? "You can retry as often as you like."
                      : "Runs in your browser before it is graded."}
                  </p>
                  {submitButton}
                </div>
              )}

              {/* ── Result ──────────────────────────────────────────── */}
              {result && !freePractice && (
                <div
                  id="exercise-result"
                  ref={resultRef}
                  role="status"
                  aria-live="polite"
                  className={cn(
                    "mt-6 scroll-mt-4 rounded-2xl border p-5",
                    passed
                      ? "border-emerald-500/30 bg-emerald-50 dark:border-emerald-500/30 dark:bg-emerald-500/[0.08]"
                      : "border-red-500/25 bg-red-50 dark:border-red-500/30 dark:bg-red-500/[0.08]"
                  )}
                >
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-1.5">
                    {passed ? (
                      <CheckCircle className="h-5 w-5 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                    ) : (
                      <XCircle className="h-5 w-5 text-red-600 dark:text-red-400" aria-hidden="true" />
                    )}
                    <span className={cn("text-base font-semibold", passed ? "text-emerald-800 dark:text-emerald-300" : "text-red-800 dark:text-red-300")}>
                      {passed ? `Passed — ${result.score}%` : `Failed — ${result.score}%`}
                    </span>
                    {shortResult && (
                      <span className="text-sm font-medium text-ink-secondary">
                        {shortResult.passed}/{shortResult.total} key terms
                      </span>
                    )}
                    {!shortResult && !passed && !result.error_message && (
                      <span className="text-sm text-ink-secondary">Not quite yet. Check the explanation below.</span>
                    )}
                  </div>

                  {/* Short-answer feedback: matched, missed, model answer */}
                  {shortResult && (
                    <div className="mt-4 space-y-3">
                      {shortResult.details?.map((test: any, i: number) => (
                        <div key={i} className="space-y-2.5">
                          {test.matched?.length > 0 && (
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span className="mr-1 text-xs font-semibold uppercase tracking-[0.12em] text-emerald-700 dark:text-emerald-400">
                                Matched
                              </span>
                              {test.matched.map((term: string) => (
                                <span
                                  key={term}
                                  className="rounded-full border border-emerald-600/25 bg-emerald-500/10 px-2.5 py-1 text-xs font-medium text-emerald-800 dark:border-emerald-400/30 dark:text-emerald-200"
                                >
                                  {term}
                                </span>
                              ))}
                            </div>
                          )}
                          {test.missed?.length > 0 && (
                            <div className="flex flex-wrap items-center gap-1.5">
                              <span className="mr-1 text-xs font-semibold uppercase tracking-[0.12em] text-red-700 dark:text-red-400">
                                Missed
                              </span>
                              {test.missed.map((term: string) => (
                                <span
                                  key={term}
                                  className="rounded-full border border-red-600/25 bg-red-500/10 px-2.5 py-1 text-xs font-medium text-red-800 dark:border-red-400/30 dark:text-red-200"
                                >
                                  {term}
                                </span>
                              ))}
                            </div>
                          )}
                          {test.feedback && (
                            <p className="text-sm leading-relaxed text-ink-secondary">{test.feedback}</p>
                          )}
                        </div>
                      ))}
                      {shortResult.details?.[0]?.model_answer && (
                        <div className="rounded-xl bg-surface p-4 ring-1 ring-inset ring-border">
                          <p className="text-xs font-semibold uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
                            Model answer
                          </p>
                          <p className="mt-1.5 whitespace-pre-wrap text-sm leading-relaxed text-ink">
                            {shortResult.details[0].model_answer}
                          </p>
                        </div>
                      )}
                    </div>
                  )}

                  {/* Numeric / code errors and test breakdown */}
                  {!shortResult && result.error_message && (
                    <p className="mt-3 whitespace-pre-wrap text-sm leading-relaxed text-ink-secondary">
                      {result.error_message}
                    </p>
                  )}
                  {!shortResult && result.test_results?.details?.length > 0 && (
                    <ul className="mt-3 space-y-1.5">
                      {result.test_results.details.map((test: any, i: number) => (
                        <li key={i} className="text-sm">
                          <span className={test.passed ? "text-emerald-700 dark:text-emerald-400" : "text-red-700 dark:text-red-400"}>
                            {test.passed ? "✓" : "✕"}
                          </span>{" "}
                          <span className="text-ink-secondary">{test.label || test.test}</span>
                          {!test.passed && test.error && (
                            <pre className="mt-1 whitespace-pre-wrap pl-5 text-xs text-red-700 dark:text-red-300">{test.error}</pre>
                          )}
                        </li>
                      ))}
                    </ul>
                  )}

                  {solution && (
                    <pre className="mt-3 overflow-x-auto whitespace-pre-wrap rounded-xl bg-surface p-3.5 text-xs leading-relaxed text-ink ring-1 ring-inset ring-border">
                      {solution}
                    </pre>
                  )}

                  {!passed && (
                    <p className="mt-3 text-xs text-ink-tertiary">
                      This question is now in your mistakes notebook. It will come back for review, and you can try it again now.
                    </p>
                  )}

                  <div className="mt-4 flex flex-wrap items-center gap-2">
                    {!passed || shortAnswer ? (
                      <Button size="sm" onClick={retry} leftIcon={<RotateCcw className="h-3.5 w-3.5" />}>
                        Try again
                      </Button>
                    ) : null}
                    {!shortAnswer && (
                      <Button variant="outline" size="sm" onClick={revealSolution} leftIcon={<BookOpen className="h-3.5 w-3.5" />}>
                        {passed ? "Show reference answer" : "Show a worked answer"}
                      </Button>
                    )}
                    <Link href="/practice" className="ml-auto">
                      <Button variant="ghost" size="sm" rightIcon={<ArrowRight className="h-3.5 w-3.5" />}>
                        Back to practice
                      </Button>
                    </Link>
                  </div>
                </div>
              )}
            </div>
          </div>
        </section>
      </div>
    </div>
  );
}
