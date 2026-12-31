"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useParams, useRouter } from "next/navigation";
import { ApiError, courses as coursesApi, learning, users as usersApi } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Rating } from "@/components/ui/ProgressBar";
import { EmptyState, PageLoader } from "@/components/ui/States";
import { PageHeader } from "@/components/ui/PageHeader";
import { formatDuration, difficultyColor, formatDate } from "@/lib/utils";
import { subjectMeta } from "@/lib/subjects";
import {
  Star, ArrowRight, CheckCircle2, ChevronRight, MessageSquare, Circle, Play, Clock, BookOpen,
} from "lucide-react";
import toast from "react-hot-toast";
import type { Review } from "@/lib/types";

type ModuleWithLessons = {
  id: string;
  title: string;
  slug: string;
  lesson_count: number;
  estimated_duration_minutes: number | null;
  lessons?: { id: string; slug: string; title: string }[];
};

export default function CoursePage() {
  const { slug } = useParams<{ slug: string }>();
  const { isAuthenticated } = useAuth();
  const router = useRouter();
  const queryClient = useQueryClient();
  const [reviewRating, setReviewRating] = useState(5);
  const [reviewText, setReviewText] = useState("");
  const [reviewOpen, setReviewOpen] = useState(false);

  const { data: course, isLoading, error } = useQuery({
    queryKey: ["course", slug],
    queryFn: () => coursesApi.get(slug),
    retry: (count, err) => !(err instanceof ApiError && (err.status === 404 || err.status === 410)) && count < 1,
  });
  // Archived courses answer 410 with a friendly message: show it instead of
  // pretending the course never existed, and skip the follow-up requests.
  const archived = error instanceof ApiError && error.status === 410;
  const missing = error instanceof ApiError && error.status === 404;

  const { data: modules, isLoading: modulesLoading } = useQuery({
    queryKey: ["modules", slug],
    queryFn: () => coursesApi.getModules(slug),
    enabled: !archived && !missing,
  });

  const { data: reviews } = useQuery({
    queryKey: ["reviews", slug],
    queryFn: () => coursesApi.getReviews(slug),
    enabled: !archived && !missing,
  });

  // An enrolled learner must not be asked to enrol again, and the course page
  // is the natural place to continue from.
  const { data: enrollments } = useQuery({
    queryKey: ["enrollments"],
    queryFn: () => usersApi.getEnrollments(),
    enabled: isAuthenticated,
  });
  const enrolled = !!enrollments?.some((e) => e.course?.slug === slug);

  const { data: progress } = useQuery({
    queryKey: ["course-progress", slug],
    queryFn: () => learning.getCourseProgress(slug),
    enabled: isAuthenticated && enrolled,
  });
  const completedIds = new Set(progress?.completed_lesson_ids ?? []);

  const reviewMutation = useMutation({
    mutationFn: (data: { rating: number; review?: string }) => coursesApi.createReview(slug, data),
    onSuccess: () => {
      setReviewText("");
      setReviewOpen(false);
      queryClient.invalidateQueries({ queryKey: ["reviews", slug] });
      queryClient.invalidateQueries({ queryKey: ["course", slug] });
      toast.success("Review posted. Thank you!");
    },
    onError: (e: unknown) => {
      const apiErr = e as { detail?: string };
      toast.error(apiErr?.detail || "Could not post review.");
    },
  });

  const handleEnroll = async () => {
    if (!course) return;
    if (!isAuthenticated) {
      router.push(`/login?redirect=${encodeURIComponent(`/courses/${slug}`)}`);
      return;
    }
    try {
      await usersApi.enroll(course.id);
      toast.success("Enrolled successfully!");
      queryClient.invalidateQueries({ queryKey: ["enrollments"] });
      queryClient.invalidateQueries({ queryKey: ["course", slug] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
    } catch (err: unknown) {
      const apiErr = err as { detail?: string };
      if (apiErr.detail === "Already enrolled") {
        toast.error("You're already enrolled in this course");
      } else {
        toast.error("Failed to enroll. Please try again.");
      }
    }
  };

  if (isLoading) return <PageLoader />;
  if (archived) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <EmptyState
          title="This course has been archived"
          description={(error as ApiError).message || "This course is no longer available. Browse the current CBSE Class 11 subjects instead."}
          action={<Link href="/courses"><Button rightIcon={<ArrowRight className="h-4 w-4" />}>Browse CBSE courses</Button></Link>}
        />
      </div>
    );
  }
  if (missing || !course) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <EmptyState
          title="Course not found"
          description="We could not find this course. Browse the current CBSE Class 11 subjects instead."
          action={<Link href="/courses"><Button rightIcon={<ArrowRight className="h-4 w-4" />}>Browse CBSE courses</Button></Link>}
        />
      </div>
    );
  }

  const meta = subjectMeta(course.slug, course.title);
  const Icon = meta.icon;
  const totalLessons = progress?.total_lessons ?? course.lesson_count;
  const doneLessons = progress?.completed_lessons ?? 0;
  const pct = progress?.progress_percentage ?? 0;
  const remaining = Math.max(0, totalLessons - doneLessons);
  const ctaLabel = enrolled ? "Continue learning" : isAuthenticated ? "Enroll Now" : "Start Learning";
  const nextLessonSlug = progress?.next_lesson?.lesson_slug;
  const continueHref = nextLessonSlug
    ? `/courses/${slug}/learn?lesson=${nextLessonSlug}`
    : `/courses/${slug}/learn`;

  const cta = (
    <Button
      size="lg"
      onClick={() => (enrolled ? router.push(continueHref) : handleEnroll())}
      rightIcon={<ArrowRight className="h-4 w-4" />}
    >
      {ctaLabel}
    </Button>
  );

  return (
    <div className="mx-auto max-w-5xl space-y-10">
      <PageHeader
        backHref="/courses"
        backLabel="All courses"
        title={course.title}
        description={course.description}
      >
        <div className={`mt-6 flex flex-wrap items-center gap-4 rounded-2xl border border-border p-5 sm:p-6 ${meta.band}`}>
          <span className={`flex h-14 w-14 flex-shrink-0 items-center justify-center rounded-2xl bg-surface shadow-sm ring-1 ring-border ${meta.iconTint}`} aria-hidden="true">
            <Icon className="h-7 w-7" />
          </span>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <Badge size="sm" className={difficultyColor(course.difficulty)}>{course.difficulty}</Badge>
              <span className="text-xs text-ink-tertiary">
                {course.module_count} modules · {course.lesson_count} lessons
                {course.estimated_duration_minutes ? ` · ${formatDuration(course.estimated_duration_minutes)}` : ""}
              </span>
            </div>
            {enrolled && (
              <div className="mt-3">
                <div className="flex items-center justify-between text-xs text-ink-secondary">
                  <span>
                    {doneLessons} of {totalLessons} lessons done
                    {remaining > 0 ? ` · ${remaining} to go` : " · all done"}
                  </span>
                  <span className="font-medium tabular-nums">{Math.round(pct)}%</span>
                </div>
                <div className="mt-1.5 h-2 overflow-hidden rounded-full bg-surface-tertiary">
                  <div className="h-full rounded-full bg-coral-500 transition-all duration-500" style={{ width: `${Math.min(100, pct)}%` }} />
                </div>
              </div>
            )}
          </div>
          <div className="w-full sm:w-auto">{cta}</div>
        </div>
      </PageHeader>

      <div className="grid items-start gap-8 lg:grid-cols-[minmax(0,1fr)_300px]">
        <div className="min-w-0 space-y-10">
          {/* What you'll learn */}
          {course.learning_objectives && course.learning_objectives.length > 0 && (
            <section>
              <h2 className="font-display text-2xl font-medium tracking-tight text-ink">What you&apos;ll learn</h2>
              <ul className="mt-4 grid gap-x-8 gap-y-3 sm:grid-cols-2">
                {course.learning_objectives.map((obj, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm leading-relaxed text-ink-secondary">
                    <CheckCircle2 className="mt-0.5 h-4 w-4 flex-shrink-0 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
                    {obj}
                  </li>
                ))}
              </ul>
            </section>
          )}

          {/* Course map */}
          <section id="curriculum" className="scroll-mt-24">
            <div className="mb-4 flex flex-wrap items-end justify-between gap-2">
              <h2 className="font-display text-2xl font-medium tracking-tight text-ink">Course map</h2>
              <p className="text-sm text-ink-tertiary">
                {course.module_count} modules · {course.lesson_count} lessons
              </p>
            </div>

            {modules ? (
              <ol className="space-y-3">
                {(modules as ModuleWithLessons[]).map((mod, idx) => {
                  const lessons = mod.lessons ?? [];
                  const done = lessons.filter((l) => completedIds.has(l.id)).length;
                  const total = lessons.length || mod.lesson_count;
                  const isDone = enrolled && total > 0 && done === total;
                  const isCurrent = enrolled && !isDone && progress?.next_lesson?.module_slug === mod.slug;
                  const firstOpen = lessons.find((l) => !completedIds.has(l.id)) ?? lessons[0];
                  const href = firstOpen
                    ? `/courses/${slug}/learn?lesson=${firstOpen.slug}`
                    : `/courses/${slug}/learn`;
                  return (
                    <li key={mod.id}>
                      <Link
                        href={href}
                        className="group flex items-center gap-4 rounded-2xl border border-border bg-surface p-4 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                      >
                        <span
                          className={`flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl text-sm font-semibold tabular-nums ${
                            isDone
                              ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400"
                              : isCurrent
                                ? "bg-coral-500 text-on-coral"
                                : "bg-surface-tertiary text-ink-secondary dark:bg-white/[0.06]"
                          }`}
                        >
                          {isDone ? <CheckCircle2 className="h-5 w-5" aria-hidden="true" /> : String(idx + 1).padStart(2, "0")}
                        </span>
                        <div className="min-w-0 flex-1">
                          <h3 className="truncate text-[15px] font-medium text-ink">{mod.title}</h3>
                          <p className="mt-0.5 text-xs text-ink-tertiary">
                            {total} {total === 1 ? "lesson" : "lessons"}
                            {mod.estimated_duration_minutes ? ` · ${formatDuration(mod.estimated_duration_minutes)}` : ""}
                          </p>
                        </div>
                        {enrolled && (
                          <span
                            className={`hidden flex-shrink-0 rounded-full px-2.5 py-1 text-[11px] font-medium sm:inline-flex ${
                              isDone
                                ? "bg-emerald-500/10 text-emerald-700 dark:text-emerald-400"
                                : isCurrent
                                  ? "bg-coral-500/10 text-coral-700 dark:text-coral-400"
                                  : "bg-surface-tertiary text-ink-tertiary"
                            }`}
                          >
                            {isDone ? "Done" : isCurrent ? `${done} of ${total} · Next` : "Not started"}
                          </span>
                        )}
                        <ChevronRight className="h-4 w-4 flex-shrink-0 text-ink-tertiary transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
                      </Link>
                    </li>
                  );
                })}
              </ol>
            ) : modulesLoading ? (
              <div className="space-y-3">
                {Array.from({ length: 4 }).map((_, i) => (
                  <div key={i} className="h-[72px] animate-pulse rounded-2xl border border-border bg-surface" />
                ))}
              </div>
            ) : (
              <p className="text-sm text-ink-tertiary">The course map is not available right now.</p>
            )}
          </section>

          {/* Prerequisites */}
          {course.prerequisites && course.prerequisites.length > 0 && (
            <section>
              <h2 className="font-display text-xl font-medium tracking-tight text-ink">Before you begin</h2>
              <ul className="mt-3 space-y-2">
                {course.prerequisites.map((pre, i) => (
                  <li key={i} className="flex items-start gap-2.5 text-sm leading-relaxed text-ink-secondary">
                    <span className="mt-2 h-1.5 w-1.5 flex-shrink-0 rounded-full bg-coral-500" aria-hidden="true" />
                    {pre}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>

        {/* Side column */}
        <aside className="min-w-0 space-y-4 lg:sticky lg:top-20">
          <Card padding="md">
            {enrolled ? (
              <>
                <p className="text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">Your progress</p>
                <p className="mt-2 font-display text-3xl font-medium leading-none text-ink tabular-nums">{Math.round(pct)}%</p>
                <p className="mt-2 text-sm text-ink-secondary">
                  {remaining > 0
                    ? `You are ${remaining} lesson${remaining === 1 ? "" : "s"} from finishing this subject.`
                    : "You have finished every lesson. Great work."}
                </p>
                <div className="mt-4 space-y-2">
                  <Button className="w-full" onClick={() => router.push(continueHref)} rightIcon={<ArrowRight className="h-4 w-4" />}>
                    {remaining > 0 ? "Continue learning" : "Review lessons"}
                  </Button>
                  <Link href="/revision" className="block">
                    <Button variant="outline" className="w-full" leftIcon={<BookOpen className="h-4 w-4" />}>
                      Revise this subject
                    </Button>
                  </Link>
                </div>
              </>
            ) : (
              <>
                <p className="text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">Ready to start?</p>
                <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
                  {course.lesson_count} lessons and {course.module_count} modules.{" "}
                  {course.exercise_count === 0
                    ? "Clear notes and worked examples for every chapter."
                    : "Practice questions for every chapter."}
                </p>
                <div className="mt-4 space-y-2">
                  <Button className="w-full" onClick={handleEnroll} rightIcon={<ArrowRight className="h-4 w-4" />}>
                    {ctaLabel}
                  </Button>
                  <Link href="#curriculum" className="block">
                    <Button variant="outline" className="w-full" leftIcon={<Play className="h-4 w-4" />}>
                      Preview the course map
                    </Button>
                  </Link>
                </div>
              </>
            )}
          </Card>

          <Card padding="md">
            <p className="text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">At a glance</p>
            <dl className="mt-3 space-y-2.5 text-sm">
              <div className="flex items-center justify-between gap-3">
                <dt className="text-ink-secondary">Level</dt>
                <dd><Badge size="sm" className={difficultyColor(course.difficulty)}>{course.difficulty}</Badge></dd>
              </div>
              <div className="flex items-center justify-between gap-3">
                <dt className="text-ink-secondary">Lessons</dt>
                <dd className="font-medium text-ink tabular-nums">{course.lesson_count}</dd>
              </div>
              <div className="flex items-center justify-between gap-3">
                <dt className="text-ink-secondary">Study time</dt>
                <dd className="flex items-center gap-1.5 font-medium text-ink">
                  <Clock className="h-3.5 w-3.5 text-ink-tertiary" aria-hidden="true" />
                  {formatDuration(course.estimated_duration_minutes)}
                </dd>
              </div>
              <div className="flex items-center justify-between gap-3">
                <dt className="text-ink-secondary">Access</dt>
                <dd className="font-medium text-ink">{course.is_free ? "Free" : "Full course"}</dd>
              </div>
            </dl>
          </Card>
        </aside>
      </div>

      {/* Reviews */}
      <section className="border-t border-border pt-8">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-3">
            <h2 className="flex items-center gap-2 font-display text-2xl font-medium tracking-tight text-ink">
              <MessageSquare className="h-5 w-5 text-coral-500" aria-hidden="true" /> Student reviews
            </h2>
            {course.rating_count > 0 && <Rating value={course.rating_average} count={course.rating_count} size="md" />}
          </div>
          {isAuthenticated && (
            <Button variant="outline" size="sm" onClick={() => setReviewOpen((v) => !v)} aria-expanded={reviewOpen}>
              {reviewOpen ? "Cancel" : "Write a review"}
            </Button>
          )}
        </div>

        {isAuthenticated && reviewOpen && (
          <Card padding="md" className="mb-4">
            <div className="mb-3 flex items-center gap-1">
              {[1, 2, 3, 4, 5].map((n) => (
                <button
                  key={n}
                  type="button"
                  onClick={() => setReviewRating(n)}
                  aria-label={`${n} star${n > 1 ? "s" : ""}`}
                  className="rounded-full p-1"
                >
                  <Star className={n <= reviewRating ? "h-6 w-6 fill-amber-400 text-amber-400" : "h-6 w-6 text-ink-tertiary"} aria-hidden="true" />
                </button>
              ))}
            </div>
            <textarea
              value={reviewText}
              onChange={(e) => setReviewText(e.target.value)}
              rows={3}
              placeholder="What did you think of this course?"
              aria-label="Your review"
              className="mb-3 w-full rounded-xl border border-border bg-surface-secondary px-3.5 py-2.5 text-sm text-ink focus:outline-none focus:ring-2 focus:ring-coral-500"
            />
            <div className="flex justify-end">
              <Button
                size="sm"
                loading={reviewMutation.isPending}
                onClick={() => reviewMutation.mutate({ rating: reviewRating, review: reviewText.trim() || undefined })}
              >
                Post review
              </Button>
            </div>
          </Card>
        )}

        {reviews && reviews.items && reviews.items.length > 0 ? (
          <div className="grid gap-3 sm:grid-cols-2">
            {reviews.items.map((r: Review) => (
              <Card key={r.id} padding="md">
                <div className="mb-2 flex items-center justify-between gap-2">
                  <p className="text-sm font-medium text-ink">{r.display_name}</p>
                  <div className="flex" aria-label={`${r.rating} out of 5 stars`}>
                    {[1, 2, 3, 4, 5].map((n) => (
                      <Star key={n} className={n <= r.rating ? "h-3.5 w-3.5 fill-amber-400 text-amber-400" : "h-3.5 w-3.5 text-ink-tertiary"} aria-hidden="true" />
                    ))}
                  </div>
                </div>
                {r.review && <p className="whitespace-pre-wrap text-sm leading-relaxed text-ink-secondary">{r.review}</p>}
                <p className="mt-2 text-xs text-ink-tertiary">{formatDate(r.created_at)}</p>
              </Card>
            ))}
          </div>
        ) : (
          <p className="text-sm text-ink-tertiary">No reviews yet. Be the first to review this course.</p>
        )}
      </section>
    </div>
  );
}
