"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, ArrowRight, Layers, Play, Search, X } from "lucide-react";
import { revision as revisionApi } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { EmptyState, ErrorState } from "@/components/ui/States";
import { cn } from "@/lib/utils";
import type { RevisionSheetDetail, RevisionSheetSummary } from "@/lib/types";

function matches(sheet: RevisionSheetSummary, query: string): boolean {
  if (!query) return true;
  const haystack = [
    sheet.title,
    sheet.summary,
    sheet.module_title,
    sheet.subject,
    sheet.course_title,
    ...sheet.headings,
    ...sheet.tags,
  ]
    .join(" ")
    .toLowerCase();
  return query
    .toLowerCase()
    .split(/\s+/)
    .filter(Boolean)
    .every((word) => haystack.includes(word));
}

function chapters(count: number) {
  return `${count} ${count === 1 ? "chapter" : "chapters"}`;
}

export function RevisionSheets({ onOpenFlashcards }: { onOpenFlashcards: () => void }) {
  const [query, setQuery] = useState("");
  const [selectedId, setSelectedId] = useState<string | null>(null);

  const listQuery = useQuery<RevisionSheetSummary[]>({
    queryKey: ["revision-sheets"],
    queryFn: () => revisionApi.getSheets(),
  });

  const detailQuery = useQuery<RevisionSheetDetail>({
    queryKey: ["revision-sheet", selectedId],
    queryFn: () => revisionApi.getSheet(selectedId as string),
    enabled: Boolean(selectedId),
  });

  const groups = useMemo(() => {
    const trimmed = query.trim();
    const map = new Map<string, { subject: string; courseSlug: string; sheets: RevisionSheetSummary[] }>();
    for (const sheet of listQuery.data ?? []) {
      if (!matches(sheet, trimmed)) continue;
      const group = map.get(sheet.subject) ?? { subject: sheet.subject, courseSlug: sheet.course_slug, sheets: [] };
      group.sheets.push(sheet);
      map.set(sheet.subject, group);
    }
    return [...map.values()].map((group) => ({
      ...group,
      sheets: [...group.sheets].sort((a, b) => a.module_order - b.module_order),
    }));
  }, [listQuery.data, query]);

  const total = listQuery.data?.length ?? 0;
  const shown = groups.reduce((sum, group) => sum + group.sheets.length, 0);

  // ── Reading view ───────────────────────────────────────────────
  if (selectedId) {
    const detail = detailQuery.data;
    return (
      <div className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3 print-hide">
          <button
            type="button"
            onClick={() => setSelectedId(null)}
            className="inline-flex items-center gap-1.5 rounded-full text-sm font-medium text-ink-secondary transition-colors hover:text-ink"
          >
            <ArrowLeft className="h-4 w-4" aria-hidden="true" /> All sheets
          </button>
          {detail && (
            <div className="flex flex-wrap items-center gap-2">
              <Button variant="outline" size="sm" leftIcon={<Layers className="h-4 w-4" />} onClick={onOpenFlashcards}>
                Open flashcards
              </Button>
              <Link href={`/practice?course=${encodeURIComponent(detail.course_slug)}`}>
                <Button size="sm" leftIcon={<Play className="h-4 w-4" />}>
                  Practise this chapter
                </Button>
              </Link>
            </div>
          )}
        </div>

        {detailQuery.isLoading ? (
          <div
            className="space-y-4 rounded-2xl border border-border bg-surface p-5 sm:p-7"
            aria-hidden="true"
          >
            <div className="h-3 w-40 animate-pulse rounded bg-surface-tertiary" />
            <div className="h-8 w-2/3 animate-pulse rounded bg-surface-tertiary" />
            <div className="h-3 w-1/2 animate-pulse rounded bg-surface-tertiary" />
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="h-4 w-full animate-pulse rounded bg-surface-secondary" />
            ))}
          </div>
        ) : detailQuery.isError || !detail ? (
          <ErrorState
            title="Couldn't load this revision sheet"
            description="Check your connection and try again."
            onRetry={() => detailQuery.refetch()}
          />
        ) : (
          <article className="print-sheet rounded-2xl border border-border bg-surface p-5 sm:p-7">
            <p className="eyebrow">
              {detail.subject} · Chapter {detail.module_order} · Revision sheet
            </p>
            <h2 className="mt-2 font-display text-2xl font-medium leading-tight text-ink sm:text-3xl">
              {detail.module_title}
            </h2>
            <p className="mt-2 max-w-2xl text-sm leading-relaxed text-ink-secondary">{detail.summary}</p>
            <p className="mt-3 text-xs text-ink-tertiary">
              {detail.item_count} items · {detail.section_count} sections · a fast recap, not the full lesson
            </p>

            <div className="mt-7 space-y-7">
              {detail.sections.map((section, index) => (
                <section key={`${section.heading}-${index}`}>
                  <h3 className="flex items-baseline gap-2 font-display text-lg font-medium text-ink">
                    <span className="font-mono text-xs font-medium tabular-nums text-coral-700 dark:text-coral-400">
                      {String(index + 1).padStart(2, "0")}
                    </span>
                    {section.heading}
                  </h3>
                  <ul className="mt-3 space-y-2.5">
                    {section.items.map((item, itemIndex) =>
                      item.kind === "formula" ? (
                        <li key={itemIndex}>
                          <pre className="max-w-full whitespace-pre-wrap break-words rounded-xl border border-border bg-surface-secondary px-3.5 py-3 font-mono text-[12.5px] leading-relaxed text-ink sm:whitespace-pre sm:break-normal">
                            {item.text}
                          </pre>
                        </li>
                      ) : (
                        <li
                          key={itemIndex}
                          className="flex gap-2.5 text-sm leading-relaxed text-ink-secondary"
                        >
                          <span
                            className="mt-[7px] h-1.5 w-1.5 flex-shrink-0 rounded-full bg-coral-500"
                            aria-hidden="true"
                          />
                          <span>{item.text}</span>
                        </li>
                      ),
                    )}
                  </ul>
                </section>
              ))}
            </div>
          </article>
        )}

        <p className="text-xs leading-relaxed text-ink-tertiary print-hide">
          A revision sheet is a short recap. Open the chapter or practise questions when you need worked examples.
        </p>
      </div>
    );
  }

  // ── List view ──────────────────────────────────────────────────
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div className="relative w-full max-w-md">
          <Search
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-ink-tertiary"
            aria-hidden="true"
          />
          <input
            type="search"
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search a subject, chapter or topic..."
            aria-label="Search revision sheets"
            className="h-10 w-full rounded-xl border border-border bg-surface pl-9 pr-9 text-sm text-ink placeholder:text-ink-tertiary transition-colors focus:border-coral-600 focus:outline-none focus:ring-2 focus:ring-coral-600 dark:focus:border-coral-500 dark:focus:ring-coral-500"
          />
          {query && (
            <button
              type="button"
              onClick={() => setQuery("")}
              aria-label="Clear search"
              className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded-full p-1 text-ink-tertiary transition-colors hover:bg-surface-tertiary hover:text-ink"
            >
              <X className="h-3.5 w-3.5" aria-hidden="true" />
            </button>
          )}
        </div>
        {total > 0 && (
          <p className="text-xs text-ink-tertiary" aria-live="polite">
            {query.trim()
              ? `${shown} of ${total} sheets`
              : `${total} sheets · ${groups.length} ${groups.length === 1 ? "subject" : "subjects"}`}
          </p>
        )}
      </div>

      {listQuery.isLoading ? (
        <div className="space-y-6" aria-hidden="true">
          <div className="h-6 w-40 animate-pulse rounded bg-surface-tertiary" />
          <div className="grid gap-3 sm:grid-cols-2">
            {Array.from({ length: 6 }).map((_, i) => (
              <div key={i} className="h-32 animate-pulse rounded-2xl border border-border bg-surface" />
            ))}
          </div>
        </div>
      ) : listQuery.isError ? (
        <ErrorState
          title="Couldn't load revision sheets"
          description="Check your connection and try again."
          onRetry={() => listQuery.refetch()}
        />
      ) : total === 0 ? (
        <EmptyState
          title="No revision sheets yet"
          description="Revision sheets for your subjects will appear here."
        />
      ) : shown === 0 ? (
        <EmptyState
          title="No sheets match your search"
          description={`Nothing found for "${query.trim()}". Try a subject name like Accountancy, or a topic like depreciation.`}
          action={
            <Button variant="outline" onClick={() => setQuery("")}>
              Clear search
            </Button>
          }
        />
      ) : (
        <div className="space-y-7">
          {groups.map((group) => (
            <section key={group.subject} aria-labelledby={`subject-${group.courseSlug}`}>
              <div className="mb-3 flex items-baseline justify-between gap-3">
                <h2 id={`subject-${group.courseSlug}`} className="font-display text-xl font-medium text-ink">
                  {group.subject}
                </h2>
                <span className="text-xs text-ink-tertiary">{chapters(group.sheets.length)}</span>
              </div>
              <div className="grid gap-3 sm:grid-cols-2">
                {group.sheets.map((sheet) => (
                  <button
                    key={sheet.id}
                    type="button"
                    onClick={() => setSelectedId(sheet.id)}
                    className={cn(
                      "group flex h-full flex-col rounded-2xl border border-border bg-surface p-4 text-left transition-colors",
                      "hover:border-coral-300 hover:bg-surface-secondary/40 dark:hover:border-coral-500/40 dark:hover:bg-surface",
                      "focus-visible:outline-2 focus-visible:outline-offset-2",
                    )}
                  >
                    <span className="flex items-center justify-between gap-2 text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">
                      <span>Chapter {sheet.module_order}</span>
                      <span className="normal-case tracking-normal">{sheet.item_count} items</span>
                    </span>
                    <span className="mt-1.5 font-display text-[17px] font-medium leading-snug text-ink transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400">
                      {sheet.module_title}
                    </span>
                    <span className="mt-1 line-clamp-2 flex-1 text-sm leading-relaxed text-ink-secondary">
                      {sheet.summary}
                    </span>
                    <span className="mt-3 inline-flex items-center gap-1 text-xs font-medium text-coral-700 dark:text-coral-400">
                      Open sheet
                      <ArrowRight
                        className="h-3.5 w-3.5 transition-transform group-hover:translate-x-0.5"
                        aria-hidden="true"
                      />
                    </span>
                  </button>
                ))}
              </div>
            </section>
          ))}
        </div>
      )}
    </div>
  );
}
