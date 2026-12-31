"use client";

import { useState } from "react";
import Link from "next/link";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { classroom, courses } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { PageLoader, ErrorState, EmptyState } from "@/components/ui/States";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { PageHeader } from "@/components/ui/PageHeader";
import { Segmented } from "@/components/ui/Tabs";
import {
  Library, Search, FileText, Link2, StickyNote, Video, Database, Plus, ExternalLink,
} from "lucide-react";
import type { LibraryResourceItem } from "@/lib/types";

const TYPE_META: Record<string, { icon: React.ElementType; label: string; className: string }> = {
  link: { icon: Link2, label: "Link", className: "text-sky-700 dark:text-sky-400 bg-sky-500/10" },
  pdf: { icon: FileText, label: "PDF", className: "text-red-700 dark:text-red-400 bg-red-500/10" },
  note: { icon: StickyNote, label: "Note", className: "text-amber-700 dark:text-amber-400 bg-amber-500/10" },
  video: { icon: Video, label: "Video", className: "text-violet-700 dark:text-violet-400 bg-violet-500/10" },
  dataset: { icon: Database, label: "Dataset", className: "text-emerald-700 dark:text-emerald-400 bg-emerald-500/10" },
};

const TYPES = ["all", "link", "pdf", "note", "video", "dataset"] as const;

const fieldClass =
  "w-full rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm text-ink outline-none placeholder:text-ink-tertiary focus:border-coral-400 focus:ring-2 focus:ring-coral-500/30";

export default function LibraryPage() {
  const { user } = useAuth();
  const staff = user?.role === "teacher" || user?.role === "admin" || user?.role === "superadmin";
  const queryClient = useQueryClient();
  const [search, setSearch] = useState("");
  const [term, setTerm] = useState("");
  const [type, setType] = useState<string>("all");
  const [composerOpen, setComposerOpen] = useState(false);

  const resources = useQuery({
    queryKey: ["classroom-resources", term, type],
    queryFn: () => classroom.resources({ q: term, resource_type: type === "all" ? undefined : type }),
  });

  const courseList = useQuery({
    queryKey: ["courses-for-classroom"],
    queryFn: () => courses.list(),
    enabled: staff,
  });

  const create = useMutation({
    mutationFn: (payload: Parameters<typeof classroom.createResource>[0]) => classroom.createResource(payload),
    onSuccess: () => {
      setComposerOpen(false);
      queryClient.invalidateQueries({ queryKey: ["classroom-resources"] });
    },
  });

  const items = resources.data?.items ?? [];
  const hasFilters = term.trim().length > 0 || type !== "all";

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <PageHeader
        title="Library"
        description="Textbooks, formula sheets, datasets and project notes from your classes."
        actions={
          staff ? (
            <Button size="sm" leftIcon={<Plus className="h-4 w-4" />} onClick={() => setComposerOpen((v) => !v)} aria-expanded={composerOpen}>
              Add resource
            </Button>
          ) : undefined
        }
      />

      {staff && composerOpen && (
        <form
          className="grid gap-3 rounded-2xl border border-border bg-surface p-5 sm:grid-cols-2"
          onSubmit={(event) => {
            event.preventDefault();
            const form = new FormData(event.currentTarget);
            create.mutate({
              title: String(form.get("title")),
              description: String(form.get("description") || "") || undefined,
              resource_type: String(form.get("resource_type")) as "link" | "pdf" | "note" | "video" | "dataset",
              course_id: String(form.get("course_id") || "") || undefined,
              url: String(form.get("url") || "") || undefined,
              content: String(form.get("content") || "") || undefined,
              tags: String(form.get("tags") || "").split(",").map((tag) => tag.trim()).filter(Boolean),
            });
          }}
        >
          <input name="title" required placeholder="Title" aria-label="Title" className={fieldClass} />
          <select name="resource_type" defaultValue="link" aria-label="Resource type" className={fieldClass}>
            <option value="link">Link</option>
            <option value="pdf">PDF</option>
            <option value="note">Note</option>
            <option value="video">Video</option>
            <option value="dataset">Dataset</option>
          </select>
          <input name="description" placeholder="Short description" aria-label="Short description" className={`${fieldClass} sm:col-span-2`} />
          <select name="course_id" defaultValue="" aria-label="Course" className={fieldClass}>
            <option value="">Whole school</option>
            {(courseList.data?.items ?? []).map((course) => (
              <option key={course.id} value={course.id}>{course.title}</option>
            ))}
          </select>
          <input name="tags" placeholder="Tags, comma separated" aria-label="Tags" className={fieldClass} />
          <input name="url" placeholder="URL (for link, PDF or video)" aria-label="URL" className={`${fieldClass} sm:col-span-2`} />
          <textarea name="content" rows={3} placeholder="Note body or dataset preview" aria-label="Content" className={`${fieldClass} sm:col-span-2`} />
          <div className="flex justify-end gap-2 sm:col-span-2">
            <Button type="button" variant="ghost" size="sm" onClick={() => setComposerOpen(false)}>Cancel</Button>
            <Button type="submit" size="sm" loading={create.isPending}>Save resource</Button>
          </div>
          {create.isError && <p role="alert" className="text-sm text-red-600 sm:col-span-2">{(create.error as Error)?.message}</p>}
        </form>
      )}

      <div className="space-y-3">
        <form
          className="flex gap-2"
          role="search"
          onSubmit={(event) => {
            event.preventDefault();
            setTerm(search.trim());
          }}
        >
          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search titles and descriptions"
            aria-label="Search the library"
            className={`${fieldClass} flex-1`}
          />
          <Button type="submit" size="md" variant="outline" aria-label="Search library">
            <Search className="h-4 w-4" aria-hidden="true" />
          </Button>
        </form>
        <Segmented
          ariaLabel="Resource type"
          value={type}
          onChange={setType}
          options={TYPES.map((entry) => ({ value: entry, label: entry === "all" ? "All" : entry === "pdf" ? "PDF" : entry[0].toUpperCase() + entry.slice(1) }))}
        />
      </div>

      {resources.isLoading ? (
        <PageLoader label="Opening the library..." />
      ) : resources.error || !resources.data ? (
        <ErrorState title="Couldn't load the library" description="Check your connection and try again." onRetry={() => resources.refetch()} />
      ) : items.length === 0 ? (
        hasFilters ? (
          <EmptyState
            title="Nothing matches that search"
            description="Try a shorter search or another resource type."
            icon={<Library className="h-5 w-5" />}
            action={
              <Button
                size="sm"
                variant="outline"
                onClick={() => {
                  setSearch("");
                  setTerm("");
                  setType("all");
                }}
              >
                Clear search and filters
              </Button>
            }
          />
        ) : (
          <EmptyState
            title="Nothing has been shared yet"
            description="Your teachers have not added class resources to the library yet. Every chapter already has full notes and a revision sheet to study from."
            icon={<Library className="h-5 w-5" />}
            action={
              <div className="flex flex-wrap items-center justify-center gap-2">
                <Link
                  href="/revision"
                  className="inline-flex h-9 items-center rounded-full border border-border bg-surface px-4 text-sm font-medium text-ink transition-colors hover:bg-surface-tertiary"
                >
                  Open revision sheets
                </Link>
                <Link
                  href="/courses"
                  className="inline-flex h-9 items-center rounded-full border border-border bg-surface px-4 text-sm font-medium text-ink transition-colors hover:bg-surface-tertiary"
                >
                  Browse courses
                </Link>
              </div>
            }
          />
        )
      ) : (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {items.map((resource: LibraryResourceItem) => {
            const meta = TYPE_META[resource.resource_type] ?? TYPE_META.link;
            const Icon = meta.icon;
            return (
              <article key={resource.id} className="flex flex-col rounded-2xl border border-border bg-surface p-4">
                <div className="flex items-center justify-between gap-2">
                  <span className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-[11px] font-semibold ${meta.className}`}>
                    <Icon className="h-3 w-3" aria-hidden="true" /> {meta.label}
                  </span>
                  {resource.course_title && (
                    <span className="max-w-[60%] truncate text-[11px] text-ink-tertiary">{resource.course_title}</span>
                  )}
                </div>
                <h2 className="mt-2.5 font-display text-lg font-medium leading-snug text-ink">{resource.title}</h2>
                {resource.description && <p className="mt-1 line-clamp-3 text-sm leading-relaxed text-ink-secondary">{resource.description}</p>}
                {resource.content && resource.resource_type !== "link" && (
                  <details className="mt-2">
                    <summary className="cursor-pointer text-xs font-medium text-coral-700 dark:text-coral-400">Preview</summary>
                    <pre className="mt-2 max-h-40 overflow-auto whitespace-pre-wrap rounded-xl bg-surface-secondary p-2.5 text-xs text-ink-secondary dark:bg-white/[0.04]">{resource.content}</pre>
                  </details>
                )}
                <div className="mt-auto flex items-center justify-between gap-2 pt-3.5">
                  <div className="flex flex-wrap gap-1">
                    {resource.tags.slice(0, 3).map((tag) => (
                      <Badge key={tag} size="sm" variant="outline">{tag}</Badge>
                    ))}
                  </div>
                  {resource.url && (
                    <a
                      href={resource.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex flex-shrink-0 items-center gap-1 text-xs font-medium text-coral-700 hover:underline dark:text-coral-400"
                    >
                      Open <ExternalLink className="h-3 w-3" aria-hidden="true" />
                    </a>
                  )}
                </div>
              </article>
            );
          })}
        </div>
      )}
    </div>
  );
}
