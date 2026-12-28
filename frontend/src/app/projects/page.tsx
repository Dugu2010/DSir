"use client";

import { useQuery } from "@tanstack/react-query";
import Link from "next/link";
import { projects } from "@/lib/api";
import { Badge } from "@/components/ui/Badge";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import { FolderKanban, ChevronRight, Clock, Star } from "lucide-react";
import { difficultyColor } from "@/lib/utils";

export default function ProjectsPage() {
  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["projects"],
    queryFn: () => projects.list(),
  });

  if (isLoading) return <PageLoader label="Loading projects..." />;
  if (error || !data) {
    return (
      <ErrorState title="Couldn't load projects" description="Check your connection and try again." onRetry={() => refetch()} />
    );
  }

  const items: any[] = data.items || [];

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <PageHeader title="Projects" description="Apply what you have learned by building something real." />

      {items.length === 0 ? (
        <EmptyState title="No projects yet" description="Projects will appear here once they're published." icon={<FolderKanban className="h-5 w-5" />} />
      ) : (
        <div className="grid gap-3 sm:grid-cols-2">
          {items.map((p) => (
            <Link key={p.id} href={`/projects/${p.id}`} className="group block">
              <article className="flex h-full flex-col rounded-2xl border border-border bg-surface p-5 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40">
                <div className="mb-2.5 flex items-start justify-between gap-3">
                  {p.course_title ? (
                    <span className="truncate text-[11px] font-medium uppercase tracking-[0.12em] text-coral-700 dark:text-coral-400">{p.course_title}</span>
                  ) : (
                    <span />
                  )}
                  <Badge size="sm" className={difficultyColor(p.difficulty)}>
                    {p.difficulty}
                  </Badge>
                </div>
                <h2 className="font-display text-lg font-medium leading-snug text-ink transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400">
                  {p.title}
                </h2>
                <p className="mb-4 mt-1 line-clamp-2 text-sm leading-relaxed text-ink-secondary">{p.description}</p>
                <div className="mt-auto flex flex-wrap items-center gap-x-4 gap-y-1.5 border-t border-border pt-3.5 text-xs text-ink-tertiary">
                  {p.is_capstone && (
                    <span className="flex items-center gap-1 font-medium text-amber-700 dark:text-amber-400">
                      <Star className="h-3.5 w-3.5 fill-current" aria-hidden="true" /> Capstone
                    </span>
                  )}
                  {p.estimated_duration_hours && (
                    <span className="flex items-center gap-1 tabular-nums">
                      <Clock className="h-3.5 w-3.5" aria-hidden="true" /> About {p.estimated_duration_hours}h
                    </span>
                  )}
                  <span className="ml-auto inline-flex items-center gap-1 font-medium text-coral-700 transition-all group-hover:gap-2 dark:text-coral-400">
                    Open <ChevronRight className="h-3.5 w-3.5" aria-hidden="true" />
                  </span>
                </div>
              </article>
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}
