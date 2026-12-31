"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import {
  users, learning, practice, revision as revisionApi, quizzes as quizzesApi, classroom,
} from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { ProgressRing } from "@/components/ui/ProgressRing";
import { SectionHeading } from "@/components/ui/PageHeader";
import { EmptyState, ErrorState, PageLoader } from "@/components/ui/States";
import { subjectMeta } from "@/lib/subjects";
import { formatDuration } from "@/lib/utils";
import type {
  AssignmentItem, CalendarEventItem, CourseListItem, Dashboard, ExamPace, Flashcard, KnowledgeItem, Mistake, QuizListItem, WeakestChapter,
} from "@/lib/types";
import {
  ArrowRight, BookOpen, Brain, CalendarDays, CheckCircle2, ClipboardCheck,
  Clock, Flame, Layers, PenLine, RotateCcw, Sparkles, Target, Trophy,
} from "lucide-react";

type BadgeTone = "coral" | "neutral";
interface Tone { tone: BadgeTone }

interface PlanTask {
  id: string;
  icon: React.ElementType;
  title: string;
  subtitle: string;
  meta?: string;
  href: string;
  cta: string;
}

function greetingFor(hour: number): string {
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

function startOfDay(date: Date): Date {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate());
}

function dayKey(date: Date): string {
  return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
}

/** Monday-first week around today. */
function buildWeek(today: Date): Date[] {
  const monday = new Date(today);
  const dow = (monday.getDay() + 6) % 7; // Mon = 0 … Sun = 6
  monday.setDate(monday.getDate() - dow);
  return Array.from({ length: 7 }, (_, i) => {
    const d = new Date(monday);
    d.setDate(monday.getDate() + i);
    return d;
  });
}

export default function TodayPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [goalEditorOpen, setGoalEditorOpen] = useState(false);

  const { data, isLoading, error, refetch } = useQuery<Dashboard>({
    queryKey: ["dashboard"],
    queryFn: () => users.getDashboard(),
  });

  const { data: pace } = useQuery<ExamPace>({
    queryKey: ["exam-pace"],
    queryFn: () => users.getExamPace(),
    retry: false,
  });

  const { data: knowledge } = useQuery<KnowledgeItem[]>({
    queryKey: ["knowledge"],
    queryFn: () => users.getKnowledge(),
  });
  const { data: mistakes } = useQuery<Mistake[]>({
    queryKey: ["mistakes", "due"],
    queryFn: () => practice.getMistakes({ due_only: true, limit: 5 }),
  });
  // Weakest chapter from real graded practice results (null when nothing is
  // unpassed yet), so "Practise" opens that chapter's next question directly.
  const { data: weakestChapter } = useQuery<WeakestChapter | null>({
    queryKey: ["weakest-chapter"],
    queryFn: () => practice.weakestChapter(),
    retry: false,
  });
  const { data: dueCards } = useQuery<Flashcard[]>({
    queryKey: ["due-flashcards"],
    queryFn: () => revisionApi.getDueFlashcards(),
  });
  const { data: quizData } = useQuery({
    queryKey: ["quizzes"],
    queryFn: () => quizzesApi.list({ size: "100" }),
    retry: false,
  });
  const { data: upcomingData } = useQuery({
    queryKey: ["today-assignments"],
    queryFn: () => classroom.assignments({ status: "upcoming" }),
    retry: false,
  });
  const { data: calendarEvents } = useQuery<CalendarEventItem[]>({
    queryKey: ["today-calendar"],
    queryFn: () => classroom.calendar(),
    retry: false,
  });
  const { data: recentlyViewed } = useQuery({
    queryKey: ["recently-viewed"],
    queryFn: () => learning.getRecentlyViewed(),
    retry: false,
  });

  const topCourse = data?.continue_learning?.[0]?.course;
  const { data: courseProgress } = useQuery({
    queryKey: ["course-progress", topCourse?.slug],
    queryFn: () => learning.getCourseProgress(topCourse!.slug),
    enabled: !!topCourse,
  });

  const updateGoal = useMutation({
    mutationFn: users.updateDailyGoal,
    onSuccess: async () => {
      setGoalEditorOpen(false);
      await queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    },
  });

  const now = useMemo(() => new Date(), []);
  const week = useMemo(() => buildWeek(now), [now]);

  const upcomingEvents = useMemo(() => {
    const list = (calendarEvents ?? [])
      .filter((event) => new Date(event.starts_at).getTime() >= startOfDay(now).getTime())
      .sort((a, b) => new Date(a.starts_at).getTime() - new Date(b.starts_at).getTime());
    return list;
  }, [calendarEvents, now]);

  const nextExam = upcomingEvents.find((event) => event.event_type === "exam") ?? null;
  const eventDays = useMemo(() => {
    const set = new Set<string>();
    for (const event of upcomingEvents) set.add(dayKey(new Date(event.starts_at)));
    return set;
  }, [upcomingEvents]);

  if (isLoading) return <PageLoader label="Preparing your day" />;
  if (error || !data) {
    return (
      <ErrorState
        title="Couldn't load your day"
        description="Check your connection and try again."
        onRetry={() => refetch()}
      />
    );
  }

  const { stats } = data;
  const firstName = (user?.display_name || data.user.display_name || "").split(" ")[0] || "there";
  const goal = data.daily_goal;
  const goalMinutes = goal?.target_minutes ?? 30;
  const doneMinutes = goal?.actual_minutes ?? 0;
  const goalPct = goalMinutes > 0 ? Math.min(100, Math.round((doneMinutes / goalMinutes) * 100)) : 0;

  // ── Build today's plan from real learner state ─────────────────────
  // In the last three weeks before the first paper (pace.phase === "revise")
  // revision comes first and the next chapter is only an optional last item.
  const revisionPhase = pace?.phase === "revise";
  const tasks: PlanTask[] = [];
  const examShort = pace
    ? new Date(`${pace.exam_date}T00:00:00`).toLocaleDateString("en-GB", { day: "numeric", month: "short" })
    : null;
  const dailyTarget =
    pace && pace.lessons_per_day > 0 && examShort
      ? `${pace.lessons_per_day} lesson${pace.lessons_per_day === 1 ? "" : "s"} a day to finish before ${examShort}`
      : null;
  const nextLesson = courseProgress?.next_lesson ?? null;
  const lessonTasks: PlanTask[] = [];
  if (topCourse && nextLesson) {
    lessonTasks.push({
      id: "lesson",
      icon: BookOpen,
      title: nextLesson.lesson_title,
      subtitle: `Continue ${topCourse.title}`,
      meta: `Lesson ${courseProgress?.completed_lessons ?? 0} of ${courseProgress?.total_lessons ?? topCourse.lesson_count}${nextLesson.module_title ? ` · ${nextLesson.module_title}` : ""}${dailyTarget ? ` · ${dailyTarget}` : ""}`,
      href: `/courses/${topCourse.slug}/learn?lesson=${nextLesson.lesson_slug}`,
      cta: "Continue lesson",
    });
  } else if (pace?.next_lesson) {
    // No course in progress yet: the plan starts with the same lesson the
    // exam countdown paces to, so Today does not offer a random quiz first.
    const planLesson = pace.next_lesson;
    lessonTasks.push({
      id: "lesson",
      icon: BookOpen,
      title: planLesson.lesson_title,
      subtitle: `${planLesson.course_title} · ${planLesson.module_title}`,
      meta: `Lesson ${planLesson.lesson_number} of ${planLesson.lessons_in_chapter}${dailyTarget ? ` · ${dailyTarget}` : ""}`,
      href: `/courses/${planLesson.course_slug}/learn?lesson=${planLesson.lesson_slug}`,
      cta: "Start lesson",
    });
  }

  const nextAssignment: AssignmentItem | undefined = upcomingData?.items?.[0];
  if (nextAssignment) {
    const due = new Date(nextAssignment.due_at);
    tasks.push({
      id: "assignment",
      icon: ClipboardCheck,
      title: `Hand in: ${nextAssignment.title}`,
      subtitle: `Due ${due.toLocaleDateString("en-GB", { day: "numeric", month: "short" })}${nextAssignment.course_title ? ` · ${nextAssignment.course_title}` : ""}`,
      href: "/assignments",
      cta: "Open",
    });
  }

  const cardCount = dueCards?.length ?? 0;
  if (cardCount > 0) {
    tasks.push({
      id: "cards",
      icon: Layers,
      title: `Review ${cardCount} flashcard${cardCount === 1 ? "" : "s"}`,
      subtitle: "Cards due today. A short review keeps them in memory.",
      meta: `About ${Math.max(1, Math.round(cardCount * 0.5))} min`,
      href: "/revision",
      cta: "Start review",
    });
  }

  const mistakeCount = mistakes?.length ?? 0;
  if (mistakeCount > 0 && mistakes) {
    tasks.push({
      id: "mistakes",
      icon: RotateCcw,
      title: `Fix ${mistakeCount} mistake${mistakeCount === 1 ? "" : "s"}`,
      subtitle: mistakes[0].exercise_title,
      meta: "Wrong answers come back so you can master them",
      href: `/practice/${mistakes[0].exercise_id}`,
      cta: "Try again",
    });
  }

  const weakTopic = (knowledge ?? [])
    .filter((item) => item.assessment_count > 0 && item.level !== "mastered")
    .sort((a, b) => a.mastery_level - b.mastery_level)[0];
  // A chapter task first, built from real practice results: one tap opens the
  // unpassed question in the chapter the learner is scoring worst on.
  if (weakestChapter) {
    tasks.push({
      id: "weakest-chapter",
      icon: Target,
      title: `Redo practice: ${weakestChapter.lesson_title}`,
      subtitle: `${weakestChapter.course_title} · ${Math.round(weakestChapter.accuracy)}% best score on ${weakestChapter.attempted_exercises} question${weakestChapter.attempted_exercises === 1 ? "" : "s"}`,
      meta: `Your weakest chapter · ${weakestChapter.passed_exercises} of ${weakestChapter.attempted_exercises} passed`,
      href: weakestChapter.practice_href,
      cta: "Practise",
    });
  }
  if (weakTopic) {
    tasks.push({
      id: "weak",
      icon: Target,
      title: `Practise ${weakTopic.topic}`,
      subtitle: "Your weakest topic right now. One question is enough.",
      meta: `${Math.round(weakTopic.mastery_level)}% mastery`,
      href: "/practice",
      cta: "Practise",
    });
  }

  const allQuizzes: QuizListItem[] = quizData?.items ?? [];
  const courseQuiz = topCourse
    ? allQuizzes.find((q) => q.course_slug === topCourse.slug && q.kind !== "mock_exam")
    : undefined;
  const nextQuiz = courseQuiz ?? allQuizzes.find((q) => q.kind !== "mock_exam" && q.course_slug?.startsWith("cbse-"));
  if (nextQuiz) {
    tasks.push({
      id: "quiz",
      icon: CheckCircle2,
      title: `Try a quick quiz: ${nextQuiz.title}`,
      subtitle: `${nextQuiz.question_count} questions${nextQuiz.time_limit_minutes ? ` · ${nextQuiz.time_limit_minutes} min` : " · no timer"} · pass ${nextQuiz.passing_score}%`,
      href: `/quizzes/${nextQuiz.id}`,
      cta: "Start quiz",
    });
  }

  if (revisionPhase) {
    const hasRevisionWork = cardCount > 0 || mistakeCount > 0 || Boolean(weakTopic) || Boolean(weakestChapter);
    const mockPaper = allQuizzes.find((q) => q.kind === "mock_exam" && q.course_slug?.startsWith("cbse-"));
    if (!hasRevisionWork && mockPaper) {
      tasks.unshift({
        id: "mock",
        icon: Trophy,
        title: `Take a mock exam: ${mockPaper.title}`,
        subtitle: `${mockPaper.question_count} questions${mockPaper.time_limit_minutes ? ` · ${mockPaper.time_limit_minutes} min` : ""} · pass ${mockPaper.passing_score}%`,
        meta: "A timed paper is the best rehearsal for exam day",
        href: `/quizzes/${mockPaper.id}`,
        cta: "Open paper",
      });
    }
    // The next chapter stays available, but last and only if a slot is free.
    tasks.push(...lessonTasks);
  } else {
    tasks.unshift(...lessonTasks);
  }

  const plan = tasks.slice(0, 5);
  const leadTask = plan[0] ?? null;

  // What to do now in the revision window (last three weeks before the exam).
  const reviseLead = !revisionPhase
    ? null
    : cardCount > 0
      ? {
          title: `Review your ${cardCount} due flashcard${cardCount === 1 ? "" : "s"}`,
          subtitle: "Cards due today. A short review keeps them fresh for the exam.",
          href: "/revision",
          cta: "Start review",
        }
      : weakestChapter
        ? {
            title: `Redo practice: ${weakestChapter.lesson_title}`,
            subtitle: `${Math.round(weakestChapter.accuracy)}% best score on ${weakestChapter.attempted_exercises} question${weakestChapter.attempted_exercises === 1 ? "" : "s"} in ${weakestChapter.course_title}.`,
            href: weakestChapter.practice_href,
            cta: "Practise",
          }
      : weakTopic
        ? {
            title: `Practise ${weakTopic.topic}`,
            subtitle: "Your weakest topic right now. One question is enough.",
            href: "/practice",
            cta: "Practise",
          }
        : {
            title: "Take a mock exam today",
            subtitle: "A full paper under timed conditions is the best revision you can do right now.",
            href: "/exams",
            cta: "Open mock exams",
          };
  const daysToExam = pace?.days_left ?? 0;
  const courses: CourseListItem[] = data.recommended_courses.slice(0, 5);

  const examDaysAway = nextExam
    ? Math.max(0, Math.ceil((startOfDay(new Date(nextExam.starts_at)).getTime() - startOfDay(now).getTime()) / 86400000))
    : 0;

  return (
    <div className="mx-auto max-w-5xl space-y-8">
      {/* ── Greeting ─────────────────────────────────────────────────── */}
      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-sm text-ink-tertiary">
            {now.toLocaleDateString("en-GB", { weekday: "long", day: "numeric", month: "long" })}
          </p>
          <h1 className="mt-1 font-display text-[2rem] font-medium leading-[1.1] tracking-tight text-ink sm:text-4xl">
            {greetingFor(now.getHours())}, <span className="text-coral-700 dark:text-coral-400">{firstName}</span>.
          </h1>
          <p className="mt-2 text-[15px] text-ink-secondary">
            {plan.length > 0 ? "Here is your plan for today. Start with the first item." : "Let's pick a subject and start with one small step."}
          </p>
        </div>
        <div className="flex items-center gap-2 rounded-full bg-surface px-3.5 py-2 ring-1 ring-inset ring-border">
          <Flame className="h-4 w-4 text-coral-500" aria-hidden="true" />
          <span className="text-sm font-medium text-ink">
            {stats.current_streak > 0 ? `${stats.current_streak}-day streak` : "Start a streak today"}
          </span>
        </div>
      </header>

      {/* ── Exam countdown and weekly pace ───────────────────────────── */}
      {pace && pace.total_chapters > 0 && (() => {
        const examDay = new Date(`${pace.exam_date}T00:00:00`);
        const examDateLabel = examDay.toLocaleDateString("en-GB", {
          weekday: "long", day: "numeric", month: "long", year: "numeric",
        });
        const remainingLessons = Math.max(0, pace.total_lessons - pace.lessons_done);
        const shownChapters = pace.this_week_chapters.slice(0, 6);
        const hiddenChapters = pace.this_week_chapters.length - shownChapters.length;
        return (
          <section
            aria-labelledby="exam-countdown"
            data-testid="exam-pace"
            className="rounded-2xl border border-coral-500/25 bg-coral-500/[0.05] p-5 sm:p-6 dark:border-coral-500/25 dark:bg-coral-500/[0.07]"
          >
            <div className="flex flex-wrap items-start gap-4">
              <span
                className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-xl bg-coral-500 text-on-coral"
                aria-hidden="true"
              >
                <CalendarDays className="h-5 w-5" />
              </span>
              <div className="min-w-0 flex-1">
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
                  CBSE Class 11 exams
                </p>
                <h2
                  id="exam-countdown"
                  className="mt-1 font-display text-2xl font-medium leading-tight tracking-tight text-ink sm:text-[1.75rem]"
                >
                  {pace.days_left === 0
                    ? "Exams start today"
                    : `Exams start in ${pace.days_left} day${pace.days_left === 1 ? "" : "s"}`}
                </h2>
                <p className="mt-1 text-sm text-ink-secondary">
                  {examDateLabel}
                  {pace.days_left > 0
                    ? pace.days_left <= 7
                      ? ` · ${pace.days_left} day${pace.days_left === 1 ? "" : "s"} to go`
                      : ` · ${pace.weeks_left} week${pace.weeks_left === 1 ? "" : "s"} to go`
                    : ""}
                  {" · "}{pace.chapters_done} of {pace.total_chapters} chapters done
                </p>
              </div>
            </div>

            {revisionPhase ? (
              <>
                <p className="mt-4 text-[15px] leading-relaxed text-ink">
                  {daysToExam === 0
                    ? "Exams start today. Keep it light: a quick flashcard review, then rest."
                    : daysToExam === 1
                      ? "One day to go. Revise what you already know: due flashcards, your mistakes and one timed paper — not new chapters."
                      : "Exams are close. Spend today revising: due flashcards, your mistakes and a timed mock paper instead of starting new chapters."}
                </p>
                <div className="mt-4 flex flex-wrap gap-2">
                  <Link
                    href="/revision"
                    className="inline-flex h-10 items-center gap-2 rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
                  >
                    Revise with flashcards <ArrowRight className="h-4 w-4" aria-hidden="true" />
                  </Link>
                  <Link
                    href="/exams"
                    className="inline-flex h-10 items-center gap-2 rounded-full border border-border px-5 text-sm font-medium text-ink transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                  >
                    Take a mock exam
                  </Link>
                </div>
              </>
            ) : (
              <p className="mt-4 text-[15px] leading-relaxed text-ink">
                {remainingLessons > 0 ? (
                  <>
                    To cover every chapter, aim for about{" "}
                    <strong className="font-semibold">{pace.lessons_per_week} lesson{pace.lessons_per_week === 1 ? "" : "s"} a week</strong>
                    {" "}(about {pace.lessons_per_day} a day).
                  </>
                ) : (
                  "Every chapter is done. Use the weeks left to revise and practise."
                )}
              </p>
            )}

            {!revisionPhase && shownChapters.length > 0 && (
              <div className="mt-4 border-t border-coral-500/20 pt-4">
                <p className="text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
                  This week&apos;s chapters
                </p>
                <ul className="mt-2.5 grid gap-1.5 sm:grid-cols-2">
                  {shownChapters.map((chapter) => {
                    const meta = subjectMeta(chapter.course_slug, chapter.course_title);
                    const href = chapter.lesson_slug
                      ? `/courses/${chapter.course_slug}/learn?lesson=${chapter.lesson_slug}`
                      : `/courses/${chapter.course_slug}`;
                    return (
                      <li key={`${chapter.course_slug}-${chapter.module_title}`}>
                        <Link
                          href={href}
                          className="flex h-full items-center justify-between gap-3 rounded-xl bg-surface px-3.5 py-2.5 text-sm ring-1 ring-inset ring-border transition-colors hover:ring-coral-300 dark:hover:ring-coral-500/40"
                        >
                          <span className="min-w-0">
                            <span className={`block text-[11px] font-semibold uppercase tracking-[0.1em] ${meta.accentText}`}>
                              {meta.label}
                            </span>
                            <span className="mt-0.5 block truncate font-medium text-ink">{chapter.module_title}</span>
                          </span>
                          <span className="flex-shrink-0 text-xs tabular-nums text-ink-tertiary">
                            {chapter.lessons_this_week} lesson{chapter.lessons_this_week === 1 ? "" : "s"}
                          </span>
                        </Link>
                      </li>
                    );
                  })}
                </ul>
                {hiddenChapters > 0 && (
                  <p className="mt-2 text-xs text-ink-tertiary">
                    And {hiddenChapters} more chapter{hiddenChapters === 1 ? "" : "s"} this week.
                  </p>
                )}
              </div>
            )}
          </section>
        );
      })()}

      {/* ── The one next thing to do ─────────────────────────────────── */}
      {pace && pace.total_chapters > 0 && (
        <section
          aria-labelledby="do-this-now"
          data-testid="do-this-now"
          className="rounded-2xl border border-border bg-surface p-5 sm:p-6"
        >
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="min-w-0 flex-1">
              <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
                <Target className="h-3.5 w-3.5 text-coral-700 dark:text-coral-400" aria-hidden="true" /> Do this now
              </p>
              {reviseLead ? (
                <>
                  <h2
                    id="do-this-now"
                    className="mt-1.5 font-display text-xl font-medium leading-snug tracking-tight text-ink sm:text-2xl"
                  >
                    {reviseLead.title}
                  </h2>
                  <p className="mt-1 text-sm text-ink-secondary">{reviseLead.subtitle}</p>
                  <p className="mt-3 text-xs font-semibold uppercase tracking-[0.1em] text-ink-tertiary">
                    {daysToExam === 0 ? "Exams start today" : `Exams start in ${daysToExam} day${daysToExam === 1 ? "" : "s"}`} · revise, don&apos;t start new chapters
                  </p>
                </>
              ) : pace.next_lesson ? (
                <>
                  <h2
                    id="do-this-now"
                    className="mt-1.5 font-display text-xl font-medium leading-snug tracking-tight text-ink sm:text-2xl"
                  >
                    {pace.next_lesson.lesson_title}
                  </h2>
                  <p className="mt-1 text-sm text-ink-secondary">
                    {pace.next_lesson.course_title} · {pace.next_lesson.module_title} · Lesson{" "}
                    {pace.next_lesson.lesson_number} of {pace.next_lesson.lessons_in_chapter}
                  </p>
                  {(() => {
                    const next = pace.next_lesson!;
                    const covers = [next.description, ...(next.objectives || [])]
                      .map((item) => (item || "").trim())
                      .filter(Boolean);
                    if (covers.length === 0) return null;
                    return (
                      <div className="mt-3">
                        <p className="text-xs font-semibold uppercase tracking-[0.1em] text-ink-tertiary">
                          What it covers
                        </p>
                        <ul className="mt-1.5 space-y-1 text-sm leading-relaxed text-ink-secondary">
                          {covers.slice(0, 3).map((item, i) => (
                            <li key={i} className="flex gap-2">
                              <span aria-hidden="true" className="mt-[7px] h-1 w-1 flex-shrink-0 rounded-full bg-coral-500" />
                              <span>{item}</span>
                            </li>
                          ))}
                        </ul>
                      </div>
                    );
                  })()}
                </>
              ) : (
                <>
                  <h2
                    id="do-this-now"
                    className="mt-1.5 font-display text-xl font-medium leading-snug tracking-tight text-ink sm:text-2xl"
                  >
                    Every chapter is done. Next: revise and practise.
                  </h2>
                  <p className="mt-1 text-sm text-ink-secondary">
                    Use flashcards or a mock exam to keep everything fresh until exam day.
                  </p>
                  <div className="mt-4 flex flex-wrap gap-2">
                    <Link
                      href="/revision"
                      className="inline-flex h-10 items-center gap-2 rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
                    >
                      Revise with flashcards <ArrowRight className="h-4 w-4" aria-hidden="true" />
                    </Link>
                    <Link
                      href="/exams"
                      className="inline-flex h-10 items-center gap-2 rounded-full border border-border px-5 text-sm font-medium text-ink transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                    >
                      Take a mock exam
                    </Link>
                  </div>
                </>
              )}
            </div>
            {reviseLead ? (
              <Link
                href={reviseLead.href}
                data-testid="do-this-now-start"
                className="inline-flex h-11 flex-shrink-0 items-center gap-2 rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-night-500"
              >
                {reviseLead.cta} <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            ) : pace.next_lesson && (
              <Link
                href={`/courses/${pace.next_lesson.course_slug}/learn?lesson=${pace.next_lesson.lesson_slug}`}
                data-testid="do-this-now-start"
                className="inline-flex h-11 flex-shrink-0 items-center gap-2 rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral-500 focus-visible:ring-offset-2 dark:focus-visible:ring-offset-night-500"
              >
                Start <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            )}
          </div>
        </section>
      )}

      <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,1fr)_320px]">
        {/* ── Plan ───────────────────────────────────────────────────── */}
        <div className="min-w-0 space-y-6">
          <Card padding="none" className="overflow-hidden">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-border px-5 py-4 sm:px-6">
              <div>
                <h2 className="font-display text-xl font-medium tracking-tight text-ink">Today&apos;s plan</h2>
                <p className="mt-0.5 text-sm text-ink-secondary">
                  {plan.length > 0
                    ? `${plan.length} small task${plan.length === 1 ? "" : "s"} picked from your progress${dailyTarget ? ` · ${dailyTarget}` : ""}.`
                    : "Nothing is due yet. Choose what to study first."}
                </p>
              </div>
              {leadTask && (
                <Link href={leadTask.href} className="w-full sm:w-auto">
                  <Button size="lg" className="w-full sm:w-auto" rightIcon={<ArrowRight className="h-4 w-4" />}>
                    Start studying
                  </Button>
                </Link>
              )}
            </div>

            {plan.length === 0 ? (
              <div className="px-5 py-6 sm:px-6">
                <EmptyState
                  className="border-0 bg-transparent py-8"
                  icon={<BookOpen className="h-5 w-5" />}
                  title="Your first session is one click away"
                  description="Pick a Class 11 subject. DSir opens the first lesson, gives you practice questions, and schedules revision for you."
                  action={
                    <Link href="/courses">
                      <Button rightIcon={<ArrowRight className="h-4 w-4" />}>Choose a subject</Button>
                    </Link>
                  }
                />
              </div>
            ) : (
              <ol className="divide-y divide-border" data-testid="today-plan">
                {plan.map((task, index) => {
                  const Icon = task.icon;
                  const isLead = index === 0;
                  return (
                    <li
                      key={task.id}
                      className={isLead ? "bg-coral-500/[0.045] dark:bg-coral-500/[0.07]" : ""}
                    >
                      <div className="flex flex-wrap items-center gap-4 px-5 py-4 sm:px-6">
                        <span
                          className={`flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl ${
                            isLead
                              ? "bg-coral-500 text-on-coral"
                              : "bg-surface-tertiary text-ink-secondary dark:bg-white/[0.06]"
                          }`}
                          aria-hidden="true"
                        >
                          <Icon className="h-[18px] w-[18px]" />
                        </span>
                        <div className="min-w-[13rem] flex-1">
                          <div className="flex flex-wrap items-center gap-2">
                            {isLead && (
                              <span className="rounded-full bg-coral-500/15 px-2 py-0.5 text-[10px] font-semibold uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
                                Start here
                              </span>
                            )}
                            <h3 className="text-[15px] font-medium leading-snug text-ink">{task.title}</h3>
                          </div>
                          <p className="mt-0.5 text-sm text-ink-secondary">{task.subtitle}</p>
                          {task.meta && (
                            <p className="mt-1 flex items-center gap-1.5 text-xs text-ink-tertiary">
                              <Clock className="h-3 w-3" aria-hidden="true" />
                              {task.meta}
                            </p>
                          )}
                        </div>
                        <Link href={task.href} className="ml-auto shrink-0">
                          <Button
                            variant={isLead ? "primary" : "outline"}
                            size="sm"
                            rightIcon={<ArrowRight className="h-3.5 w-3.5" />}
                          >
                            {task.cta}
                          </Button>
                        </Link>
                      </div>
                    </li>
                  );
                })}
              </ol>
            )}
          </Card>

          {/* ── Subjects ─────────────────────────────────────────────── */}
          {data.continue_learning.length > 0 ? (
            <section aria-labelledby="your-subjects">
              <SectionHeading
                id="your-subjects"
                title="Your subjects"
                action={
                  <Link
                    href="/courses"
                    className="inline-flex items-center gap-1 text-sm font-medium text-coral-700 hover:underline dark:text-coral-400"
                  >
                    All courses <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </Link>
                }
              />
              <div className="space-y-3">
                {data.continue_learning.map((enrollment) => {
                  const meta = subjectMeta(enrollment.course.slug, enrollment.course.title);
                  const Icon = meta.icon;
                  const pct = Math.round(enrollment.progress_percentage);
                  return (
                    <Link
                      key={enrollment.id}
                      href={`/courses/${enrollment.course.slug}/learn`}
                      className="group flex items-center gap-4 rounded-2xl border border-border bg-surface p-4 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                    >
                      <span className={`flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-xl ${meta.iconTint}`} aria-hidden="true">
                        <Icon className="h-5 w-5" />
                      </span>
                      <div className="min-w-0 flex-1">
                        <p className="truncate text-[15px] font-medium text-ink">{enrollment.course.title}</p>
                        <div className="mt-2 flex items-center gap-3">
                          <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface-tertiary">
                            <div className="h-full rounded-full bg-coral-500 transition-all duration-500" style={{ width: `${Math.min(100, pct)}%` }} />
                          </div>
                          <span className="w-10 flex-shrink-0 text-right text-xs tabular-nums text-ink-tertiary">{pct}%</span>
                        </div>
                      </div>
                      <ArrowRight className="h-4 w-4 flex-shrink-0 text-ink-tertiary transition-transform group-hover:translate-x-0.5 group-hover:text-coral-700 dark:group-hover:text-coral-400" aria-hidden="true" />
                    </Link>
                  );
                })}
              </div>
              {recentlyViewed && recentlyViewed.length > 0 && (
                <div className="mt-4">
                  <p className="mb-2 text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">Jump back in</p>
                  <div className="flex flex-wrap gap-2">
                    {recentlyViewed.slice(0, 5).map((item: any) => (
                      <Link
                        key={item.lesson_id}
                        href={`/courses/${item.course_slug}/learn?lesson=${item.lesson_slug}`}
                        className="max-w-full truncate rounded-full bg-surface px-3.5 py-1.5 text-[13px] text-ink-secondary ring-1 ring-inset ring-border transition-colors hover:text-ink hover:ring-coral-300 dark:hover:ring-coral-500/40"
                      >
                        {item.lesson_title}
                      </Link>
                    ))}
                  </div>
                </div>
              )}
            </section>
          ) : (
            <section aria-labelledby="pick-subject">
              <SectionHeading
                id="pick-subject"
                title="Pick a subject"
                description="Five CBSE Class 11 subjects. Every lesson is free to start."
              />
              {courses.length > 0 ? (
                <div className="grid gap-3 sm:grid-cols-2">
                  {courses.map((course) => {
                    const meta = subjectMeta(course.slug, course.title);
                    const Icon = meta.icon;
                    return (
                      <Link
                        key={course.id}
                        href={`/courses/${course.slug}`}
                        className="group flex items-start gap-3.5 rounded-2xl border border-border bg-surface p-4 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                      >
                        <span className={`flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl ${meta.iconTint}`} aria-hidden="true">
                          <Icon className="h-[18px] w-[18px]" />
                        </span>
                        <div className="min-w-0 flex-1">
                          <p className="text-[15px] font-medium leading-snug text-ink">{course.title}</p>
                          <p className="mt-1 line-clamp-2 text-sm text-ink-secondary">{course.description}</p>
                          <p className="mt-2 text-xs text-ink-tertiary">
                            {course.lesson_count} lessons · {course.module_count} modules
                          </p>
                        </div>
                      </Link>
                    );
                  })}
                </div>
              ) : (
                <p className="text-sm text-ink-tertiary">Courses are loading soon. Open the Courses page to see the catalog.</p>
              )}
            </section>
          )}
        </div>

        {/* ── Side column ────────────────────────────────────────────── */}
        <aside className="min-w-0 space-y-4">
          {/* Daily goal + week strip */}
          <Card padding="md">
            <div className="flex items-center justify-between gap-3">
              <h2 className="font-display text-lg font-medium text-ink">Today at a glance</h2>
              <button
                type="button"
                onClick={() => setGoalEditorOpen((open) => !open)}
                className="rounded-full px-2.5 py-1 text-xs font-medium text-coral-700 transition-colors hover:bg-coral-500/10 dark:text-coral-400"
                aria-expanded={goalEditorOpen}
              >
                {goalEditorOpen ? "Cancel" : "Edit goal"}
              </button>
            </div>

            <div className="mt-4 flex items-center gap-5">
              <ProgressRing
                value={goalPct}
                size={84}
                stroke={7}
                label={`${doneMinutes}m`}
                sublabel={`of ${goalMinutes}`}
                ariaLabel={`${doneMinutes} of ${goalMinutes} study minutes done today`}
              />
              <div className="min-w-0 space-y-2 text-sm">
                <p className="flex items-center gap-2 text-ink">
                  <Target className="h-4 w-4 text-coral-500" aria-hidden="true" />
                  {goal?.is_completed ? "Daily goal complete" : goalPct > 0 ? "Daily goal in progress" : "Daily goal ready"}
                </p>
                <p className="text-ink-secondary">
                  {doneMinutes >= goalMinutes
                    ? "Nice work. Anything more is a bonus."
                    : `${goalMinutes - doneMinutes} min to go today.`}
                </p>
                <p className="flex items-center gap-1.5 text-xs text-ink-tertiary">
                  <Trophy className="h-3.5 w-3.5" aria-hidden="true" />
                  {stats.lessons_completed} lesson{stats.lessons_completed === 1 ? "" : "s"} done · Level {stats.current_level}
                </p>
              </div>
            </div>

            {goalEditorOpen && (
              <form
                className="mt-4 border-t border-border pt-4"
                onSubmit={(event) => {
                  event.preventDefault();
                  const values = new FormData(event.currentTarget);
                  updateGoal.mutate({
                    target_minutes: Number(values.get("target_minutes")),
                    target_lessons: Number(values.get("target_lessons")),
                    target_exercises: Number(values.get("target_exercises")),
                  });
                }}
              >
                <div className="grid grid-cols-3 gap-3">
                  <label className="text-xs font-medium text-ink-secondary">
                    Minutes
                    <input name="target_minutes" type="number" min={5} max={480} required defaultValue={goal?.target_minutes ?? 30}
                      className="mt-1 block w-full rounded-lg border border-border bg-surface-secondary px-2.5 py-2 text-sm text-ink" />
                  </label>
                  <label className="text-xs font-medium text-ink-secondary">
                    Lessons
                    <input name="target_lessons" type="number" min={1} max={50} required defaultValue={goal?.target_lessons ?? 1}
                      className="mt-1 block w-full rounded-lg border border-border bg-surface-secondary px-2.5 py-2 text-sm text-ink" />
                  </label>
                  <label className="text-xs font-medium text-ink-secondary">
                    Exercises
                    <input name="target_exercises" type="number" min={1} max={100} required defaultValue={goal?.target_exercises ?? 2}
                      className="mt-1 block w-full rounded-lg border border-border bg-surface-secondary px-2.5 py-2 text-sm text-ink" />
                  </label>
                </div>
                {updateGoal.isError && (
                  <p role="alert" className="mt-2 text-xs text-red-600">Could not update your goal. Please try again.</p>
                )}
                <div className="mt-3 flex justify-end">
                  <Button type="submit" size="sm" loading={updateGoal.isPending}>Save goal</Button>
                </div>
              </form>
            )}

            <div className="mt-5 border-t border-border pt-4">
              <p className="mb-2 flex items-center gap-1.5 text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">
                <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" /> This week
              </p>
              <div className="grid grid-cols-7 gap-1 text-center">
                {week.map((day) => {
                  const isToday = dayKey(day) === dayKey(now);
                  const hasEvent = eventDays.has(dayKey(day));
                  const isPast = startOfDay(day).getTime() < startOfDay(now).getTime();
                  return (
                    <div key={day.toISOString()} className="flex flex-col items-center gap-1">
                      <span className="text-[10px] font-medium uppercase tracking-wide text-ink-tertiary">
                        {day.toLocaleDateString("en-GB", { weekday: "narrow" })}
                      </span>
                      <span
                        className={`flex h-8 w-8 items-center justify-center rounded-full text-sm tabular-nums ${
                          isToday
                            ? "bg-coral-500 font-semibold text-on-coral"
                            : isPast
                              ? "text-ink-tertiary"
                              : "text-ink-secondary"
                        }`}
                      >
                        {day.getDate()}
                      </span>
                      <span
                        className={`h-1.5 w-1.5 rounded-full ${hasEvent ? "bg-coral-500" : "bg-transparent"}`}
                        aria-hidden="true"
                      />
                    </div>
                  );
                })}
              </div>
            </div>
          </Card>

          {/* Next exam countdown */}
          {nextExam && (
            <Card padding="md" className="bg-coral-500/[0.06] dark:bg-coral-500/[0.08]">
              <p className="flex items-center gap-1.5 text-xs font-medium uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">
                <CalendarDays className="h-3.5 w-3.5" aria-hidden="true" /> Next exam
              </p>
              <p className="mt-2 font-display text-3xl font-medium leading-none text-ink tabular-nums">
                {examDaysAway === 0 ? "Today" : `${examDaysAway} day${examDaysAway === 1 ? "" : "s"}`}
              </p>
              <p className="mt-1.5 text-sm text-ink-secondary">
                {nextExam.title}
                <span className="mt-0.5 block text-xs text-ink-tertiary">
                  {new Date(nextExam.starts_at).toLocaleDateString("en-GB", { weekday: "short", day: "numeric", month: "short" })}
                  {nextExam.course_title ? ` · ${nextExam.course_title}` : ""}
                </span>
              </p>
              <Link href="/calendar" className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-coral-700 hover:underline dark:text-coral-400">
                Open calendar <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
              </Link>
            </Card>
          )}

          {/* AI tutor prompt */}
          <Card padding="md">
            <div className="flex items-start gap-3">
              <span className="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                <Sparkles className="h-[18px] w-[18px]" />
              </span>
              <div className="min-w-0">
                <p className="text-[15px] font-medium text-ink">Stuck on something?</p>
                <p className="mt-0.5 text-sm text-ink-secondary">
                  Ask the AI tutor to explain it in simple words, with one example.
                </p>
                <Link href="/ai" className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-coral-700 hover:underline dark:text-coral-400">
                  Open AI Tutor <ArrowRight className="h-3.5 w-3.5" aria-hidden="true" />
                </Link>
              </div>
            </div>
          </Card>
        </aside>
      </div>
    </div>
  );
}
