"use client";

import Link from "next/link";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { users } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, ErrorState, EmptyState } from "@/components/ui/States";
import { BookMarked, BookOpen, Code2, Trash2 } from "lucide-react";
import toast from "react-hot-toast";

export default function BookmarksPage() {
  const queryClient = useQueryClient();

  const { data: bookmarks, isLoading, error, refetch } = useQuery({
    queryKey: ["bookmarks"],
    queryFn: () => users.getBookmarks(),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => users.deleteBookmark(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["bookmarks"] });
      toast.success("Bookmark removed");
    },
    onError: () => toast.error("Failed to remove bookmark"),
  });

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader
        title="Bookmarks"
        description={
          bookmarks && bookmarks.length > 0
            ? `${bookmarks.length} saved ${bookmarks.length === 1 ? "item" : "items"} to come back to.`
            : "Saved lessons and exercises to come back to."
        }
      />

      {isLoading ? (
        <PageLoader />
      ) : error ? (
        <ErrorState
          title="Failed to load bookmarks"
          description="Could not connect to the server. Check your connection and try again."
          onRetry={() => refetch()}
        />
      ) : bookmarks && bookmarks.length > 0 ? (
        <ul className="space-y-2.5">
          {bookmarks.map((b: { id: string; lesson_id?: string; exercise_id?: string; note?: string; created_at: string; title?: string | null; href?: string | null }) => (
            <li key={b.id} className="flex items-center justify-between gap-3 rounded-2xl border border-border bg-surface p-4 sm:p-5">
              <div className="flex min-w-0 items-center gap-3">
                <div
                  className="flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl bg-coral-500/10 text-coral-700 dark:text-coral-400"
                  aria-hidden="true"
                >
                  {b.lesson_id ? <BookOpen className="h-5 w-5" /> : <Code2 className="h-5 w-5" />}
                </div>
                <div className="min-w-0">
                  {b.href ? (
                    <Link
                      href={b.href}
                      className="break-words text-sm font-medium text-ink transition-colors hover:text-coral-700 dark:hover:text-coral-400"
                    >
                      {b.title || (b.lesson_id ? "Lesson" : "Exercise")}
                    </Link>
                  ) : (
                    <p className="text-sm font-medium text-ink">{b.title || (b.lesson_id ? "Lesson" : "Exercise")}</p>
                  )}
                  <p className="mt-1 text-xs text-ink-tertiary">
                    {b.lesson_id ? "Lesson" : "Exercise"} · {new Date(b.created_at).toLocaleDateString()}
                  </p>
                  {b.note && <p className="mt-0.5 break-words text-xs text-ink-secondary">{b.note}</p>}
                </div>
              </div>
              <Button
                variant="ghost"
                size="sm"
                onClick={() => deleteMutation.mutate(b.id)}
                className="h-9 w-9 flex-shrink-0 p-0 text-ink-tertiary hover:bg-red-500/10 hover:text-red-600"
                aria-label={`Remove bookmark${b.note ? `: ${b.note}` : ""}`}
              >
                <Trash2 className="h-4 w-4" aria-hidden="true" />
              </Button>
            </li>
          ))}
        </ul>
      ) : (
        <EmptyState
          icon={<BookMarked className="h-5 w-5" />}
          title="No bookmarks yet"
          description="Bookmark lessons and exercises to save them for later."
          action={
            <Link
              href="/courses"
              className="inline-flex h-10 items-center rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
            >
              Browse courses
            </Link>
          }
        />
      )}
    </div>
  );
}
