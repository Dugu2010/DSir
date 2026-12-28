"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import Link from "next/link";
import { useState, useEffect, useMemo, useId } from "react";
import { courses as coursesApi, admin, auth, users as usersApi } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { CardSkeleton } from "@/components/ui/Skeleton";
import { PageHeader } from "@/components/ui/PageHeader";
import { ErrorState, EmptyState } from "@/components/ui/States";
import { formatDuration, difficultyColor } from "@/lib/utils";
import { subjectMeta } from "@/lib/subjects";
import type { CourseListItem } from "@/lib/types";
import {
  Search, X, Trash2, ArrowRight, SlidersHorizontal, Clock, BookOpen, Filter,
} from "lucide-react";

export default function CoursesPage() {
  const queryClient = useQueryClient();
  const { isAuthenticated } = useAuth();
  const [search, setSearch] = useState("");
  const [debouncedSearch, setDebouncedSearch] = useState("");
  const [difficulty, setDifficulty] = useState("");
  const [sort, setSort] = useState("popular");
  const [selectedTag, setSelectedTag] = useState("");
  const [isAdmin, setIsAdmin] = useState(false);
  const [deleteTarget, setDeleteTarget] = useState<{ id: string; title: string } | null>(null);
  const [showFilters, setShowFilters] = useState(false);

  useEffect(() => {
    const t = setTimeout(() => setDebouncedSearch(search), 300);
    return () => clearTimeout(t);
  }, [search]);

  useEffect(() => {
    auth
      .me()
      .then((u) => setIsAdmin(u?.role === "admin" || u?.role === "superadmin"))
      .catch(() => {});
  }, []);

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["courses", debouncedSearch, difficulty, sort],
    queryFn: () =>
      coursesApi.list({
        ...(debouncedSearch && { search: debouncedSearch }),
        ...(difficulty && { difficulty }),
        sort,
      }),
  });

  const { data: enrollments } = useQuery({
    queryKey: ["enrollments"],
    queryFn: () => usersApi.getEnrollments(),
    enabled: isAuthenticated,
  });

  const items: CourseListItem[] = useMemo(() => (data as any)?.items ?? [], [data]);

  const allTags = useMemo(() => {
    const tags = new Set<string>();
    items.forEach((c) => c.skill_tags?.forEach((t) => tags.add(t)));
    return Array.from(tags).sort();
  }, [items]);

  const filteredItems = useMemo(() => {
    if (!selectedTag) return items;
    return items.filter((c) => c.skill_tags?.includes(selectedTag));
  }, [items, selectedTag]);

  const progressBySlug = useMemo(() => {
    const map = new Map<string, number>();
    for (const enrollment of enrollments ?? []) {
      const slug = enrollment.course?.slug;
      if (slug) map.set(slug, Math.round(enrollment.progress_percentage));
    }
    return map;
  }, [enrollments]);

  const deleteMutation = useMutation({
    mutationFn: (courseId: string) => admin.deleteCourse(courseId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["courses"] });
      setDeleteTarget(null);
    },
  });

  const clearFilters = () => {
    setSearch("");
    setDebouncedSearch("");
    setDifficulty("");
    setSort("popular");
    setSelectedTag("");
  };

  const hasActiveFilters = Boolean(debouncedSearch || difficulty || selectedTag || sort !== "popular");

  return (
    <div className="mx-auto max-w-6xl space-y-6 pb-8">
      <PageHeader
        title="Courses"
        description="Five CBSE Class 11 subjects. Each one is a clear path of lessons, practice and revision."
      />

      {/* Search + filters */}
      <div className="space-y-3">
        <div className="flex flex-col gap-3 sm:flex-row">
          <div className="flex-1">
            <Input
              placeholder="Search subjects or topics"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              leftIcon={<Search className="h-4 w-4" />}
              aria-label="Search courses"
            />
          </div>
          <Button
            variant="outline"
            onClick={() => setShowFilters((v) => !v)}
            aria-expanded={showFilters}
            aria-controls="course-filters"
            leftIcon={<SlidersHorizontal className="h-4 w-4" />}
          >
            Filters
            {hasActiveFilters && <span className="ml-1.5 h-2 w-2 rounded-full bg-coral-500" aria-hidden="true" />}
          </Button>
        </div>

        {showFilters && (
          <div
            id="course-filters"
            className="grid gap-3 rounded-2xl border border-border bg-surface p-4 sm:grid-cols-3"
          >
            <FilterSelect
              label="Level"
              value={difficulty}
              onChange={setDifficulty}
              options={[
                { value: "", label: "All levels" },
                { value: "beginner", label: "Beginner" },
                { value: "intermediate", label: "Intermediate" },
                { value: "advanced", label: "Advanced" },
              ]}
            />
            <FilterSelect
              label="Sort"
              value={sort}
              onChange={setSort}
              options={[
                { value: "popular", label: "Most popular" },
                { value: "newest", label: "Newest first" },
                { value: "rating", label: "Highest rated" },
              ]}
            />
            {allTags.length > 0 && (
              <FilterSelect
                label="Topic"
                value={selectedTag}
                onChange={setSelectedTag}
                options={[
                  { value: "", label: "All topics" },
                  ...allTags.map((tag) => ({ value: tag, label: tag })),
                ]}
              />
            )}
            {hasActiveFilters && (
              <div className="sm:col-span-3">
                <Button variant="ghost" size="sm" onClick={clearFilters} leftIcon={<X className="h-3.5 w-3.5" />}>
                  Clear filters
                </Button>
              </div>
            )}
          </div>
        )}
      </div>

      {error && (
        <ErrorState
          title="Couldn't load courses"
          description="Check your connection and try again."
          onRetry={() => refetch()}
        />
      )}

      {isLoading && (
        <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <CardSkeleton key={i} />
          ))}
        </div>
      )}

      {!isLoading && !error && (
        filteredItems.length > 0 ? (
          <div className="grid gap-5 md:grid-cols-2 lg:grid-cols-3">
            {filteredItems.map((course) => (
              <CourseCard
                key={course.id}
                course={course}
                progress={progressBySlug.get(course.slug)}
                isAdmin={isAdmin}
                onDelete={(id, title) => setDeleteTarget({ id, title })}
              />
            ))}
          </div>
        ) : (
          <EmptyState
            icon={<Search className="h-5 w-5" />}
            title="No courses match your search"
            description="Try a different word, or clear the filters to see all five subjects."
            action={
              <Button variant="outline" onClick={clearFilters} leftIcon={<X className="h-4 w-4" />}>
                Clear filters
              </Button>
            }
          />
        )
      )}

      {/* Delete modal (admin only) */}
      {deleteTarget && (
        <div
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4 backdrop-blur-sm"
          onClick={() => setDeleteTarget(null)}
        >
          <div
            role="dialog"
            aria-modal="true"
            aria-labelledby="delete-course-title"
            className="w-full max-w-md rounded-2xl border border-border bg-surface p-6"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-red-500/10">
                <Trash2 className="h-5 w-5 text-red-600 dark:text-red-400" aria-hidden="true" />
              </div>
              <h3 id="delete-course-title" className="font-display text-lg font-medium text-ink">
                Delete course
              </h3>
            </div>
            <p className="mt-4 text-sm text-ink-secondary">
              Delete <strong className="text-ink">&ldquo;{deleteTarget.title}&rdquo;</strong> and all of its content? This cannot be undone.
            </p>
            <div className="mt-6 flex justify-end gap-2">
              <Button variant="outline" onClick={() => setDeleteTarget(null)} disabled={deleteMutation.isPending}>
                Cancel
              </Button>
              <Button variant="danger" onClick={() => deleteMutation.mutate(deleteTarget.id)} loading={deleteMutation.isPending}>
                Delete course
              </Button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

function FilterSelect({
  label,
  value,
  onChange,
  options,
}: {
  label: string;
  value: string;
  onChange: (v: string) => void;
  options: { value: string; label: string }[];
}) {
  const id = useId();
  return (
    <div>
      <label htmlFor={id} className="mb-1 flex items-center gap-1.5 text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">
        <Filter className="h-3 w-3" aria-hidden="true" />
        {label}
      </label>
      <select
        id={id}
        value={value}
        onChange={(e) => onChange(e.target.value)}
        className="h-10 w-full rounded-lg border border-border bg-surface-secondary px-3 text-sm text-ink focus:outline-none focus:ring-2 focus:ring-coral-500"
      >
        {options.map((o) => (
          <option key={o.value} value={o.value}>
            {o.label}
          </option>
        ))}
      </select>
    </div>
  );
}

function CourseCard({
  course,
  progress,
  isAdmin,
  onDelete,
}: {
  course: CourseListItem;
  progress?: number;
  isAdmin: boolean;
  onDelete: (id: string, title: string) => void;
}) {
  const meta = subjectMeta(course.slug, course.title);
  const Icon = meta.icon;
  const enrolled = progress !== undefined;

  return (
    <div className="group relative flex">
      <Link href={`/courses/${course.slug}`} className="flex w-full rounded-2xl">
        <Card hover padding="none" className="flex h-full w-full flex-col overflow-hidden">
          {/* Subject cover */}
          <div className={`relative flex h-28 items-end justify-between px-5 pb-4 ${meta.band}`}>
            <span className={`flex h-12 w-12 items-center justify-center rounded-xl bg-surface shadow-sm ring-1 ring-border ${meta.iconTint}`} aria-hidden="true">
              <Icon className="h-6 w-6" />
            </span>
            <span className={`text-xs font-semibold uppercase tracking-[0.14em] ${meta.accentText}`}>
              {meta.label}
            </span>
          </div>
          <div className="flex flex-1 flex-col p-5">
            <div className="mb-2 flex items-start justify-between gap-2">
              <Badge size="sm" className={difficultyColor(course.difficulty)}>{course.difficulty}</Badge>
            </div>
            <h2 className="font-display text-xl font-medium leading-snug text-ink transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400">
              {course.title}
            </h2>
            <p className="mt-1.5 line-clamp-2 text-sm leading-relaxed text-ink-secondary">{course.description}</p>

            <div className="mt-4 flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-ink-tertiary">
              <span className="flex items-center gap-1.5">
                <BookOpen className="h-3.5 w-3.5" aria-hidden="true" />
                {course.lesson_count} lessons
              </span>
              <span className="flex items-center gap-1.5">
                <Clock className="h-3.5 w-3.5" aria-hidden="true" />
                {formatDuration(course.estimated_duration_minutes)}
              </span>
            </div>

            {enrolled ? (
              <div className="mt-4">
                <div className="flex items-center justify-between text-xs text-ink-tertiary">
                  <span>Your progress</span>
                  <span className="font-medium tabular-nums text-ink-secondary">{progress}%</span>
                </div>
                <div className="mt-1.5 h-1.5 overflow-hidden rounded-full bg-surface-tertiary">
                  <div className="h-full rounded-full bg-coral-500" style={{ width: `${Math.min(100, progress ?? 0)}%` }} />
                </div>
              </div>
            ) : (
              <div className="flex-1" />
            )}

            <span className="mt-4 inline-flex items-center gap-1.5 text-sm font-medium text-coral-700 dark:text-coral-400">
              {enrolled ? "Continue learning" : "Open course"}
              <ArrowRight className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5" aria-hidden="true" />
            </span>
          </div>
        </Card>
      </Link>
      {isAdmin && (
        <button
          type="button"
          onClick={(e) => {
            e.preventDefault();
            e.stopPropagation();
            onDelete(course.id, course.title);
          }}
          className="absolute left-3 top-3 z-20 rounded-lg bg-red-500/90 p-2 text-white opacity-0 transition-opacity hover:bg-red-600 focus-visible:opacity-100 group-hover:opacity-100"
          aria-label={`Delete course "${course.title}"`}
          title="Delete course"
        >
          <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
        </button>
      )}
    </div>
  );
}
