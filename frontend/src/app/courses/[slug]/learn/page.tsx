"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import { useState, useCallback, useEffect, useMemo, useRef, type MouseEvent } from "react";
import { ApiError, courses as coursesApi, learning, users } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { EmptyState, PageLoader } from "@/components/ui/States";
import Sandbox from "@/components/Sandbox";
import { renderLessonContent, splitLessonSteps } from "@/lib/lessonContent";
import { extractStarterCode, formatDuration } from "@/lib/utils";
import { subjectMeta } from "@/lib/subjects";
import type { CourseStructure, Lesson } from "@/lib/types";
import {
  ChevronLeft, ChevronRight, CheckCircle2, Clock, List, X, BookMarked,
  PenLine, Sparkles, Play, Circle, ExternalLink,
} from "lucide-react";
import toast from "react-hot-toast";

export default function LearnPage() {
  const { slug } = useParams<{ slug: string }>();
  const router = useRouter();
  const queryClient = useQueryClient();
  const searchParams = useSearchParams();
  const requestedLesson = searchParams.get("lesson");

  const [activeLesson, setActiveLesson] = useState<string | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [notesOpen, setNotesOpen] = useState(false);
  const [noteText, setNoteText] = useState("");
  const [step, setStep] = useState(0);
  const [readAll, setReadAll] = useState(false);
  const sandboxRef = useRef<HTMLDivElement>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  const { data: courseStructure, isLoading: structLoading, error: structureError } = useQuery<CourseStructure[]>({
    queryKey: ["course-lessons", slug],
    queryFn: () => coursesApi.getLessons(slug),
    retry: (count, err) => !(err instanceof ApiError && (err.status === 404 || err.status === 410)) && count < 1,
  });
  // Archived (410) or unknown (404) courses get a friendly panel, not an empty player.
  const courseUnavailable =
    structureError instanceof ApiError && (structureError.status === 410 || structureError.status === 404)
      ? structureError
      : null;

  // Open the lesson the course page linked to, else resume where the learner
  // stopped, else start at the first lesson.
  const { data: courseProgress } = useQuery({
    queryKey: ["course-progress", slug],
    queryFn: () => learning.getCourseProgress(slug),
    enabled: !courseUnavailable,
  });
  const completedIds = useMemo(
    () => new Set(courseProgress?.completed_lesson_ids ?? []),
    [courseProgress]
  );

  useEffect(() => {
    if (!courseStructure || courseStructure.length === 0) return;
    if (requestedLesson) {
      setActiveLesson(requestedLesson);
      return;
    }
    if (!activeLesson) {
      const firstLesson = courseStructure[0].lessons?.[0]?.slug;
      const nextLesson = courseProgress?.next_lesson?.lesson_slug;
      setActiveLesson(nextLesson || firstLesson || null);
    }
  }, [courseStructure, activeLesson, requestedLesson, courseProgress]);

  // Find the current module and lesson position in the course.
  const { currentModuleSlug, currentModule, lessonIndex, allLessons } = useMemo(() => {
    const flat: Array<{ slug: string; moduleSlug: string; title: string }> = [];
    let moduleSlug = "";
    let moduleTitle = "";
    let moduleIdx = 0;
    let index = -1;
    (courseStructure ?? []).forEach((mod, mIdx) => {
      mod.lessons?.forEach((l) => {
        flat.push({ slug: l.slug, moduleSlug: mod.slug, title: l.title });
        if (l.slug === activeLesson) {
          moduleSlug = mod.slug;
          moduleTitle = mod.title;
          moduleIdx = mIdx;
          index = flat.length - 1;
        }
      });
    });
    return {
      currentModuleSlug: moduleSlug,
      currentModule: { slug: moduleSlug, title: moduleTitle, index: moduleIdx },
      lessonIndex: index,
      allLessons: flat,
    };
  }, [courseStructure, activeLesson]);

  const { data: lesson, isLoading: lessonLoading } = useQuery<Lesson>({
    queryKey: ["lesson", slug, currentModuleSlug, activeLesson],
    queryFn: () => learning.getLesson(slug, currentModuleSlug, activeLesson!),
    enabled: !!activeLesson && !!currentModuleSlug,
  });

  const { data: progressData } = useQuery({
    queryKey: ["lesson-progress", slug, currentModuleSlug, activeLesson],
    queryFn: () => learning.getProgress(slug, currentModuleSlug, activeLesson!),
    enabled: !!activeLesson && !!currentModuleSlug,
  });

  const progressMutation = useMutation({
    mutationFn: (data: { is_completed: boolean }) =>
      learning.updateProgress(slug, currentModuleSlug, activeLesson!, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lesson-progress", slug, currentModuleSlug, activeLesson] });
      queryClient.invalidateQueries({ queryKey: ["course-progress", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      queryClient.invalidateQueries({ queryKey: ["knowledge"] });
      toast.success("Lesson completed!");
    },
    onError: () => toast.error("Could not save your progress. Please try again."),
  });

  const { data: notes } = useQuery({
    queryKey: ["lesson-notes", lesson?.id],
    queryFn: () => users.getNotes(lesson!.id),
    enabled: !!lesson?.id && notesOpen,
  });

  const noteMutation = useMutation({
    mutationFn: (content: string) => users.createNote({ lesson_id: lesson!.id, content }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lesson-notes", lesson?.id] });
      setNoteText("");
      toast.success("Note saved");
    },
    onError: () => toast.error("Failed to save note"),
  });

  // Reset the guided steps when the lesson changes and scroll back to the top.
  useEffect(() => {
    setStep(0);
    setReadAll(false);
    scrollRef.current?.scrollTo({ top: 0 });
  }, [activeLesson, currentModuleSlug]);

  const openLesson = useCallback((lessonSlug: string) => {
    setActiveLesson(lessonSlug);
    setDrawerOpen(false);
    // Keep the URL shareable without a full reload.
    router.replace(`/courses/${slug}/learn?lesson=${lessonSlug}`, { scroll: false });
  }, [router, slug]);

  // Canonical, shareable address for a lesson. Ordinary clicks stay in the
  // single-page player; middle-click / "open in new tab" follows the link
  // through the deep-link route, which opens the same lesson.
  const lessonHref = useCallback(
    (lesson: { slug: string; moduleSlug: string }) =>
      `/courses/${slug}/learn/${lesson.moduleSlug}/${lesson.slug}`,
    [slug]
  );
  const openLessonFromLink = useCallback(
    (event: MouseEvent<HTMLAnchorElement>, lessonSlug: string) => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey || event.button !== 0) return;
      event.preventDefault();
      openLesson(lessonSlug);
    },
    [openLesson]
  );
  const linkButtonClass =
    "inline-flex h-9 items-center justify-center gap-1.5 rounded-full px-3.5 text-sm font-medium transition-all duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-coral-600 focus-visible:ring-offset-2 focus-visible:ring-offset-surface-secondary active:scale-[0.98] dark:focus-visible:ring-coral-500 dark:focus-visible:ring-offset-night-600";

  // Every lesson of the course as a real link, listed at the end of a lesson
  // so any lesson can be opened in a new tab or shared from any screen size.
  const courseLessonLinks = useMemo(() => {
    const links: Array<{ id: string; slug: string; moduleSlug: string; title: string; moduleTitle: string }> = [];
    (courseStructure ?? []).forEach((mod) => {
      (mod.lessons ?? []).forEach((l) => {
        links.push({ id: l.id, slug: l.slug, moduleSlug: mod.slug, title: l.title, moduleTitle: mod.title });
      });
    });
    return links;
  }, [courseStructure]);

  const scrollToSandbox = useCallback(() => {
    sandboxRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
  }, []);

  const nav = useMemo(() => {
    const idx = allLessons.findIndex((l) => l.slug === activeLesson);
    return {
      prev: idx > 0 ? allLessons[idx - 1] : null,
      next: idx >= 0 && idx < allLessons.length - 1 ? allLessons[idx + 1] : null,
    };
  }, [allLessons, activeLesson]);

  const { steps, guided: hasSteps } = useMemo(
    () => splitLessonSteps(lesson?.content ?? ""),
    [lesson?.content]
  );
  const guided = hasSteps && !readAll;
  const safeStep = Math.min(step, Math.max(0, steps.length - 1));
  const isLastStep = safeStep >= steps.length - 1;
  const starter = lesson ? extractStarterCode(lesson.content) : null;
  const completed = !!progressData?.is_completed;
  const totalLessons = allLessons.length;

  if (structLoading) {
    return (
      <div className="flex h-[100dvh] items-center justify-center bg-surface-secondary dark:bg-night-600">
        <PageLoader label="Opening the course" />
      </div>
    );
  }
  if (courseUnavailable) {
    return (
      <div className="flex min-h-[100dvh] items-center justify-center bg-surface-secondary p-6 dark:bg-night-600">
        <EmptyState
          title={courseUnavailable.status === 410 ? "This course has been archived" : "Course not found"}
          description={courseUnavailable.message || "This course is no longer available. Browse the current CBSE Class 11 subjects instead."}
          action={<Link href="/courses"><Button rightIcon={<ChevronRight className="h-4 w-4" />}>Browse CBSE courses</Button></Link>}
        />
      </div>
    );
  }

  const courseTitle = courseProgress?.course_title ?? "";
  const subject = subjectMeta(slug, courseTitle);
  const SubjectIcon = subject.icon;
  const stepTitle = guided ? steps[safeStep]?.title : null;
  const askPrompt = lesson
    ? `I am studying "${lesson.title}"${courseTitle ? ` in ${courseTitle}` : ""}. ${
        stepTitle
          ? `Please explain "${stepTitle}" in simple words with one example.`
          : "Explain the main idea in simple words with one example."
      }`
    : "";

  const markComplete = () => progressMutation.mutate({ is_completed: true });

  return (
    <div className="flex h-[100dvh] flex-col bg-surface-secondary text-ink dark:bg-night-600">
      {/* ── Top bar ─────────────────────────────────────────────────── */}
      <header className="flex h-14 flex-shrink-0 items-center gap-1.5 border-b border-border bg-surface px-3 sm:gap-2 sm:px-4">
        <Link
          href={`/courses/${slug}`}
          className="rounded-full p-2 text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
          aria-label="Back to course"
          title="Back to course"
        >
          <ChevronLeft className="h-5 w-5" aria-hidden="true" />
        </Link>
        <button
          type="button"
          onClick={() => setDrawerOpen(true)}
          aria-expanded={drawerOpen}
          aria-label="Open lesson list"
          className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-2 text-sm font-medium text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
        >
          <List className="h-[18px] w-[18px]" aria-hidden="true" />
          <span className="hidden sm:inline">Lessons</span>
        </button>

        <div className="mx-1 flex min-w-0 flex-1 items-center gap-2.5">
          <span className={`hidden h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg sm:flex ${subject.iconTint}`} aria-hidden="true">
            <SubjectIcon className="h-4 w-4" />
          </span>
          <div className="min-w-0">
            <p className="truncate text-sm font-medium leading-tight text-ink">{lesson?.title ?? "Lesson"}</p>
            <p className="truncate text-[11px] text-ink-tertiary">
              {courseTitle || currentModule.title}
              {totalLessons > 0 && lessonIndex >= 0 ? ` · Lesson ${lessonIndex + 1} of ${totalLessons}` : ""}
            </p>
          </div>
        </div>

        <Link
          href={`/ai?q=${encodeURIComponent(askPrompt)}`}
          aria-label="Ask AI about this lesson"
          title="Ask AI about this lesson"
          className="inline-flex h-9 items-center gap-1.5 rounded-full px-2.5 text-sm font-medium text-coral-700 transition-colors hover:bg-coral-500/10 dark:text-coral-400"
        >
          <Sparkles className="h-4 w-4" aria-hidden="true" />
          <span className="hidden md:inline">Ask AI</span>
        </Link>
        <Button
          variant="ghost"
          size="sm"
          leftIcon={<PenLine className="h-4 w-4" />}
          aria-label="Notes"
          onClick={() => setNotesOpen(true)}
        >
          <span className="hidden sm:inline">Notes</span>
        </Button>
        <Button
          variant="ghost"
          size="sm"
          leftIcon={<BookMarked className="h-4 w-4" />}
          aria-label="Bookmark"
          onClick={() => {
            if (!lesson?.id) return;
            users
              .createBookmark({ lesson_id: lesson.id })
              .then(() => toast.success("Bookmark saved"))
              .catch(() => toast.error("Failed to save bookmark"));
          }}
        >
          <span className="hidden sm:inline">Bookmark</span>
        </Button>
      </header>

      {/* ── Reading column ──────────────────────────────────────────── */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto scroll-smooth">
        {lessonLoading ? (
          <PageLoader label="Loading lesson" />
        ) : lesson ? (
          <article className="mx-auto w-full max-w-3xl px-5 py-8 sm:px-6 sm:py-12">
            <p className="text-xs font-medium uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
              {currentModule.title || "Lesson"}
            </p>
            <h1 className="mt-2 font-display text-[1.75rem] font-medium leading-[1.15] tracking-tight text-ink sm:text-[2.25rem]">
              {lesson.title}
            </h1>
            {lesson.description && (
              <p className="mt-3 text-[17px] leading-relaxed text-ink-secondary">{lesson.description}</p>
            )}
            <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-tertiary">
              {lesson.estimated_duration_minutes && (
                <span className="flex items-center gap-1.5">
                  <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                  {formatDuration(lesson.estimated_duration_minutes)}
                </span>
              )}
              {completed && (
                <span className="flex items-center gap-1.5 text-emerald-700 dark:text-emerald-400">
                  <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" /> Completed
                </span>
              )}
              {starter && (guided ? isLastStep : true) && (
                <button
                  type="button"
                  onClick={scrollToSandbox}
                  className="inline-flex items-center gap-1.5 font-medium text-coral-700 hover:underline dark:text-coral-400"
                >
                  <Play className="h-3 w-3 fill-current" aria-hidden="true" /> Jump to the code sandbox
                </button>
              )}
            </div>

            {/* In this lesson */}
            {lesson.learning_objectives && lesson.learning_objectives.length > 0 && (
              <div className="mt-7 rounded-2xl border border-border bg-surface p-5">
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-ink-tertiary">In this lesson</p>
                <ul className="mt-3 space-y-2">
                  {lesson.learning_objectives.map((obj, i) => (
                    <li key={i} className="flex items-start gap-2.5 text-sm leading-relaxed text-ink-secondary">
                      <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-coral-500" aria-hidden="true" />
                      {obj}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Guided steps */}
            {guided && (
              <div className="mt-8">
                <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
                  <p className="text-xs font-semibold uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
                    Step {safeStep + 1} of {steps.length}
                    {stepTitle ? <span className="ml-2 font-medium normal-case tracking-normal text-ink-secondary">{stepTitle}</span> : null}
                  </p>
                  <button
                    type="button"
                    onClick={() => setReadAll(true)}
                    className="text-xs font-medium text-ink-tertiary underline decoration-border underline-offset-2 transition-colors hover:text-ink"
                  >
                    Read the whole lesson
                  </button>
                </div>
                <div className="mb-7 flex gap-1.5" aria-hidden="true">
                  {steps.map((_, i) => (
                    <span
                      key={i}
                      className={`h-1.5 flex-1 rounded-full transition-colors ${
                        i <= safeStep ? "bg-coral-500" : "bg-surface-tertiary dark:bg-white/10"
                      }`}
                    />
                  ))}
                </div>
                <div className="animate-fade-in" key={safeStep}>
                  {renderLessonContent(steps[safeStep]?.body ?? "")}
                </div>
              </div>
            )}

            {/* Whole lesson */}
            {!guided && (
              <div className="mt-8">
                {hasSteps && (
                  <button
                    type="button"
                    onClick={() => {
                      setReadAll(false);
                      setStep(0);
                    }}
                    className="mb-5 inline-flex items-center gap-1.5 text-sm font-medium text-coral-700 hover:underline dark:text-coral-400"
                  >
                    <ChevronLeft className="h-4 w-4" aria-hidden="true" /> Back to guided steps
                  </button>
                )}
                {renderLessonContent(lesson.content)}
              </div>
            )}

            {/* Code sandbox */}
            {starter && (!guided || isLastStep) && (
              <div ref={sandboxRef} className="mt-10 border-t border-border pt-8">
                <h2 className="font-display text-xl font-medium text-ink">Try it yourself</h2>
                <p className="mt-1 text-sm text-ink-secondary">
                  Change the code and run it. It works right in your browser.
                </p>
                <div
                  className="mt-4 overflow-hidden rounded-2xl border border-border"
                  onClick={(event) => {
                    // Let the sandbox controls handle the click first; stop it after
                    // that so it cannot reach surrounding lesson controls.
                    event.stopPropagation();
                  }}
                >
                  <Sandbox
                    language={starter.language}
                    initialCode={starter.code}
                    height="300px"
                    showStdin={false}
                  />
                </div>
              </div>
            )}

            {/* Every lesson of the course as a real link: open in a new tab or
                share a lesson address from any screen size. */}
            {courseLessonLinks.length > 1 && (
              <nav
                aria-label="Course lessons"
                className="mt-10 border-t border-border pt-8"
              >
                <h2 className="font-display text-xl font-medium text-ink">Course lessons</h2>
                <p className="mt-1 text-sm text-ink-secondary">
                  {courseTitle || "This course"} · {courseLessonLinks.length} lessons
                </p>
                <div className="mt-4 grid gap-1 sm:grid-cols-2">
                  {courseLessonLinks.map((l) => {
                    const isCurrent = l.slug === activeLesson;
                    const isDone = completedIds.has(l.id);
                    return (
                      <Link
                        key={l.slug}
                        href={lessonHref({ slug: l.slug, moduleSlug: l.moduleSlug })}
                        onClick={(event) => openLessonFromLink(event, l.slug)}
                        aria-current={isCurrent ? "page" : undefined}
                        className={`flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-left text-sm transition-colors ${
                          isCurrent
                            ? "bg-coral-500/10 font-medium text-ink dark:bg-coral-500/15"
                            : "text-ink-secondary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                        }`}
                      >
                        {isDone ? (
                          <CheckCircle2 className="h-4 w-4 flex-shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                        ) : isCurrent ? (
                          <span className="mx-[5px] h-1.5 w-1.5 flex-shrink-0 rounded-full bg-coral-500" aria-hidden="true" />
                        ) : (
                          <span className="mx-[5px] h-1.5 w-1.5 flex-shrink-0 rounded-full bg-ink-tertiary/30" aria-hidden="true" />
                        )}
                        <span className="flex-1 truncate">{l.title}</span>
                        {isCurrent && (
                          <span className="flex-shrink-0 rounded-full bg-coral-500 px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-on-coral">
                            Now
                          </span>
                        )}
                      </Link>
                    );
                  })}
                </div>
              </nav>
            )}
          </article>
        ) : (
          <div className="p-6">
            <EmptyState
              icon={<List className="h-5 w-5" />}
              title="Choose a lesson"
              description="Open the lesson list to pick a chapter."
              action={<Button onClick={() => setDrawerOpen(true)}>Open lesson list</Button>}
            />
          </div>
        )}
      </div>

      {/* ── Action bar ──────────────────────────────────────────────── */}
      {lesson && (
        <div className="flex-shrink-0 border-t border-border bg-surface px-3 py-3 sm:px-4">
          <div className="mx-auto flex max-w-3xl items-center justify-between gap-2 sm:gap-3">
            {/* Left: previous step or previous lesson */}
            {guided && safeStep > 0 ? (
              <Button
                variant="ghost"
                size="sm"
                onClick={() => setStep((s) => Math.max(0, s - 1))}
                leftIcon={<ChevronLeft className="h-4 w-4" />}
                aria-label="Previous step"
              >
                <span className="hidden sm:inline">Previous step</span>
              </Button>
            ) : nav.prev ? (
              <Link
                href={lessonHref(nav.prev)}
                onClick={(event) => openLessonFromLink(event, nav.prev!.slug)}
                aria-label={`Previous lesson: ${nav.prev.title}`}
                className={`${linkButtonClass} text-ink-secondary hover:bg-surface-tertiary hover:text-ink`}
              >
                <ChevronLeft className="h-4 w-4" aria-hidden="true" />
                <span className="hidden sm:inline">Previous</span>
              </Link>
            ) : (
              <span />
            )}

            <div className="flex items-center gap-2">
              <Button
                variant={!completed && (!guided || isLastStep) ? "primary" : "outline"}
                size="sm"
                onClick={markComplete}
                loading={progressMutation.isPending}
                disabled={completed}
                leftIcon={completed ? <CheckCircle2 className="h-4 w-4" /> : <Circle className="h-4 w-4" />}
              >
                {completed ? "Completed" : "Mark Complete"}
              </Button>

              {guided && !isLastStep ? (
                <Button
                  size="sm"
                  onClick={() => setStep((s) => Math.min(steps.length - 1, s + 1))}
                  rightIcon={<ChevronRight className="h-4 w-4" />}
                >
                  Next step
                </Button>
              ) : nav.next ? (
                <Link
                  href={lessonHref(nav.next)}
                  onClick={(event) => openLessonFromLink(event, nav.next!.slug)}
                  aria-label={`Next lesson: ${nav.next.title}`}
                  className={`${linkButtonClass} ${
                    completed || isLastStep
                      ? "bg-coral-500 text-on-coral hover:bg-coral-600 active:bg-coral-700 dark:text-on-coral"
                      : "border border-coral-500/60 text-coral-700 hover:border-coral-500 hover:bg-coral-500/10 dark:text-coral-400"
                  }`}
                >
                  <span className="sm:hidden">Next</span>
                  <span className="hidden sm:inline">Next lesson</span>
                  <ChevronRight className="h-4 w-4" aria-hidden="true" />
                </Link>
              ) : (
                <Link href={`/courses/${slug}`}>
                  <Button variant="outline" size="sm" rightIcon={<ExternalLink className="h-3.5 w-3.5" />}>
                    Course page
                  </Button>
                </Link>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ── Lesson list drawer ──────────────────────────────────────── */}
      {drawerOpen && (
        <div className="fixed inset-0 z-50">
          <div
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={() => setDrawerOpen(false)}
            aria-hidden="true"
          />
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Lessons"
            className="absolute inset-y-0 left-0 flex w-[min(22rem,88vw)] flex-col bg-surface shadow-2xl"
          >
            <div className="flex h-14 flex-shrink-0 items-center justify-between border-b border-border px-4">
              <div className="min-w-0">
                <p className="truncate text-sm font-medium text-ink">{courseTitle || "Lessons"}</p>
                <p className="text-xs text-ink-tertiary">
                  {courseProgress ? `${courseProgress.completed_lessons} of ${courseProgress.total_lessons} lessons done` : `${totalLessons} lessons`}
                </p>
              </div>
              <button
                type="button"
                onClick={() => setDrawerOpen(false)}
                className="rounded-full p-2 text-ink-tertiary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                aria-label="Close lesson list"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto px-3 py-3 scrollbar-thin" aria-label="Course lessons">
              {(courseStructure ?? []).map((mod, modIdx) => (
                <div key={mod.id} className="mb-3">
                  <p className="px-2 pb-1.5 pt-2 text-[11px] font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
                    {String(modIdx + 1).padStart(2, "0")} · {mod.title}
                  </p>
                  <div className="space-y-0.5">
                    {(mod.lessons ?? []).map((l) => {
                      const isCurrent = l.slug === activeLesson;
                      const isDone = completedIds.has(l.id);
                      return (
                        <Link
                          key={l.slug}
                          href={lessonHref({ slug: l.slug, moduleSlug: mod.slug })}
                          onClick={(event) => openLessonFromLink(event, l.slug)}
                          aria-current={isCurrent ? "page" : undefined}
                          className={`flex w-full items-center gap-2.5 rounded-xl px-2.5 py-2 text-left text-sm transition-colors ${
                            isCurrent
                              ? "bg-coral-500/10 font-medium text-ink dark:bg-coral-500/15"
                              : "text-ink-secondary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                          }`}
                        >
                          {isDone ? (
                            <CheckCircle2 className="h-4 w-4 flex-shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                          ) : isCurrent ? (
                            <span className="mx-[5px] h-1.5 w-1.5 flex-shrink-0 rounded-full bg-coral-500" aria-hidden="true" />
                          ) : (
                            <span className="mx-[5px] h-1.5 w-1.5 flex-shrink-0 rounded-full bg-ink-tertiary/30" aria-hidden="true" />
                          )}
                          <span className="flex-1 truncate">{l.title}</span>
                          {isCurrent && (
                            <span className="flex-shrink-0 rounded-full bg-coral-500 px-1.5 py-0.5 text-[9px] font-semibold uppercase tracking-wide text-on-coral">
                              Now
                            </span>
                          )}
                        </Link>
                      );
                    })}
                  </div>
                </div>
              ))}
            </nav>
          </div>
        </div>
      )}

      {/* ── Notes modal ─────────────────────────────────────────────── */}
      {notesOpen && lesson && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
          onClick={() => setNotesOpen(false)}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Lesson notes"
            className="flex max-h-[80vh] w-full max-w-lg flex-col rounded-2xl border border-border bg-surface p-5 sm:p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="mb-4 flex items-center justify-between gap-3">
              <h3 className="truncate font-display text-lg font-medium text-ink">Notes · {lesson.title}</h3>
              <button
                type="button"
                onClick={() => setNotesOpen(false)}
                className="rounded-full p-2 text-ink-tertiary hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5"
                aria-label="Close notes"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>

            <div className="mb-4 flex-1 space-y-2 overflow-y-auto">
              {notes && notes.length > 0 ? (
                notes.map((n) => (
                  <div key={n.id} className="rounded-xl border border-border bg-surface-secondary p-3">
                    <p className="whitespace-pre-wrap text-sm text-ink">{n.content}</p>
                    <p className="mt-1.5 text-xs text-ink-tertiary">{new Date(n.created_at).toLocaleString()}</p>
                  </div>
                ))
              ) : (
                <p className="py-6 text-center text-sm text-ink-tertiary">No notes yet. Add your first note below.</p>
              )}
            </div>

            <div className="space-y-2">
              <textarea
                value={noteText}
                onChange={(e) => setNoteText(e.target.value)}
                placeholder="Write a note about this lesson..."
                aria-label="New note"
                rows={3}
                className="w-full resize-none rounded-xl border border-border bg-surface-secondary p-3 text-sm text-ink placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-coral-500"
              />
              <Button
                onClick={() => noteMutation.mutate(noteText)}
                loading={noteMutation.isPending}
                disabled={!noteText.trim()}
                size="sm"
              >
                Add note
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
