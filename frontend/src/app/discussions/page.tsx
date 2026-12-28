"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { discussions } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatStrip, Stat } from "@/components/ui/Stat";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import { MessagesSquare, Plus, ThumbsUp, ThumbsDown, CheckCircle2, MessageCircle } from "lucide-react";
import { cn, formatDate } from "@/lib/utils";
import toast from "react-hot-toast";
import type { Discussion, DiscussionReply } from "@/lib/types";

export default function DiscussionsPage() {
  const { user } = useAuth();
  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [openId, setOpenId] = useState<string | null>(null);
  const [replyText, setReplyText] = useState("");

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["discussions"],
    queryFn: () => discussions.list(),
  });

  const { data: openThread } = useQuery({
    queryKey: ["discussion", openId],
    queryFn: () => discussions.get(openId!),
    enabled: !!openId,
  });

  const createMutation = useMutation({
    mutationFn: (d: { title: string; content: string }) => discussions.create(d),
    onSuccess: () => {
      setTitle("");
      setContent("");
      setShowForm(false);
      queryClient.invalidateQueries({ queryKey: ["discussions"] });
      toast.success("Discussion posted!");
    },
    onError: () => toast.error("Could not post discussion."),
  });

  const replyMutation = useMutation({
    mutationFn: (d: { discussionId: string; content: string }) =>
      discussions.addReply(d.discussionId, { content: d.content }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["discussion", openId] });
      queryClient.invalidateQueries({ queryKey: ["discussions"] });
    },
    onError: () => toast.error("Could not post reply."),
  });

  const voteMutation = useMutation({
    mutationFn: (d: { replyId: string; direction: "up" | "down" }) =>
      discussions.voteReply(d.replyId, d.direction),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["discussion", openId] }),
    onError: (e: any) => toast.error(e?.detail || "Could not vote."),
  });

  const markSolutionMutation = useMutation({
    mutationFn: (replyId: string) => discussions.markSolution(replyId),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["discussion", openId] }),
    onError: () => toast.error("Could not mark solution."),
  });

  const items: Discussion[] = data?.items || [];
  const thread = openThread;
  const resolvedCount = items.filter((d) => d.is_resolved).length;
  const replyTotal = items.reduce((sum, d) => sum + d.reply_count, 0);
  const contributors = new Set(items.map((d) => d.user_id || d.display_name || d.id)).size;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader
        title="Discussions"
        description="Ask a question and help other learners. Mark the reply that solved it."
        actions={
          <Button onClick={() => setShowForm(!showForm)} leftIcon={<Plus className="h-4 w-4" />} size="sm" aria-expanded={showForm}>
            New Thread
          </Button>
        }
      />

      {showForm && (
        <section className="rounded-2xl border border-border bg-surface p-5" aria-label="Start a discussion">
          <h2 className="font-display text-lg font-medium text-ink">Start a discussion</h2>
          <div className="mt-4 space-y-3">
            <Input label="Title" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. How do closures work in JS?" />
            <div className="space-y-1.5">
              <label htmlFor="discussion-content" className="block text-base font-medium text-ink">Content</label>
              <textarea
                id="discussion-content"
                value={content}
                onChange={(e) => setContent(e.target.value)}
                rows={4}
                placeholder="Describe your question in detail..."
                className="w-full rounded-xl border border-border bg-surface px-3.5 py-2.5 text-sm text-ink outline-none placeholder:text-ink-tertiary focus:border-coral-400 focus:ring-2 focus:ring-coral-500/30"
              />
            </div>
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setShowForm(false)}>Cancel</Button>
              <Button size="sm" disabled={!title.trim() || !content.trim()} loading={createMutation.isPending} onClick={() => createMutation.mutate({ title, content })}>
                Post
              </Button>
            </div>
          </div>
        </section>
      )}

      {isLoading ? (
        <PageLoader label="Loading discussions..." />
      ) : error || !data ? (
        <ErrorState title="Couldn't load discussions" description="Check your connection and try again." onRetry={() => refetch()} />
      ) : items.length === 0 ? (
        <EmptyState title="No discussions yet" description="Start the first conversation!" icon={<MessagesSquare className="h-5 w-5" />} />
      ) : (
        <>
          <StatStrip className="grid-cols-2 sm:grid-cols-4">
            <Stat label="Threads" value={items.length} />
            <Stat label="Resolved" value={resolvedCount} />
            <Stat label="Replies" value={replyTotal} />
            <Stat label="Contributors" value={contributors} />
          </StatStrip>

          <div className="space-y-3">
            {items.map((d) => (
              <article
                key={d.id}
                className={cn(
                  "rounded-2xl border bg-surface p-5 transition-colors",
                  openId === d.id ? "border-coral-300 dark:border-coral-500/40" : "border-border"
                )}
              >
                <button
                  type="button"
                  className="w-full text-left"
                  onClick={() => setOpenId(openId === d.id ? null : d.id)}
                  aria-expanded={openId === d.id}
                >
                  <div className="mb-1.5 flex flex-wrap items-center gap-x-3 gap-y-1 text-xs text-ink-tertiary">
                    <span>{formatDate(d.created_at)}</span>
                    <span>by {d.display_name || "Anonymous"}</span>
                    {d.is_resolved && <Badge variant="success" size="sm" className="ml-auto">Resolved</Badge>}
                  </div>
                  <h2 className="font-display text-lg font-medium leading-snug text-ink">{d.title}</h2>
                  <p className="mb-3 mt-1.5 line-clamp-2 text-sm leading-relaxed text-ink-secondary">{d.content}</p>
                  <div className="flex items-center gap-4 text-xs text-ink-tertiary">
                    <span className="flex items-center gap-1 tabular-nums">
                      <MessageCircle className="h-3.5 w-3.5" aria-hidden="true" /> {d.reply_count} {d.reply_count === 1 ? "reply" : "replies"}
                    </span>
                    <span className="flex items-center gap-1 tabular-nums">
                      <ThumbsUp className="h-3.5 w-3.5" aria-hidden="true" /> {d.vote_count} {d.vote_count === 1 ? "vote" : "votes"}
                    </span>
                    <span className="ml-auto font-medium text-coral-700 dark:text-coral-400">
                      {openId === d.id ? "Hide replies" : "Read replies"}
                    </span>
                  </div>
                </button>

                {openId === d.id && (
                  <div className="mt-4 space-y-4 border-t border-border pt-4">
                    {thread?.replies?.length ? (
                      thread.replies.map((r: DiscussionReply) => (
                        <div
                          key={r.id}
                          className={cn(
                            "flex gap-3",
                            r.is_solution && "rounded-xl border border-emerald-500/25 bg-emerald-500/[0.05] p-3"
                          )}
                        >
                          <div
                            className="mt-0.5 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-xs font-semibold text-coral-700 dark:text-coral-400"
                            aria-hidden="true"
                          >
                            {(r.user_id as string)?.slice(0, 1)?.toUpperCase() || "U"}
                          </div>
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <span className="text-xs font-medium text-ink">{r.display_name || "Anonymous"}</span>
                              {r.is_solution && <Badge variant="success" size="sm">Solution</Badge>}
                            </div>
                            <p className="mt-1 whitespace-pre-wrap break-words text-sm leading-relaxed text-ink">{r.content}</p>
                            <div className="mt-2 flex flex-wrap items-center gap-3">
                              <button
                                type="button"
                                onClick={() => voteMutation.mutate({ replyId: r.id, direction: "up" })}
                                className="flex items-center gap-1 text-xs text-ink-tertiary transition-colors hover:text-coral-700 dark:hover:text-coral-400"
                                aria-label="Upvote reply"
                              >
                                <ThumbsUp className="h-3.5 w-3.5" aria-hidden="true" /> {r.vote_count}
                              </button>
                              <button
                                type="button"
                                onClick={() => voteMutation.mutate({ replyId: r.id, direction: "down" })}
                                className="flex items-center gap-1 text-xs text-ink-tertiary transition-colors hover:text-ink"
                                aria-label="Downvote reply"
                              >
                                <ThumbsDown className="h-3.5 w-3.5" aria-hidden="true" />
                              </button>
                              {d.user_id === user?.id && !r.is_solution && (
                                <button
                                  type="button"
                                  onClick={() => markSolutionMutation.mutate(r.id)}
                                  className="flex items-center gap-1 text-xs font-medium text-emerald-700 dark:text-emerald-400"
                                >
                                  <CheckCircle2 className="h-3.5 w-3.5" aria-hidden="true" /> Mark solution
                                </button>
                              )}
                            </div>
                          </div>
                        </div>
                      ))
                    ) : (
                      <p className="text-sm text-ink-tertiary">No replies yet. Be the first to respond.</p>
                    )}

                    <div className="flex gap-2">
                      <input
                        value={replyText}
                        onChange={(e) => setReplyText(e.target.value)}
                        placeholder="Write a reply..."
                        aria-label="Write a reply"
                        className="h-10 flex-1 rounded-full border border-border bg-surface px-4 text-sm text-ink outline-none placeholder:text-ink-tertiary focus:border-coral-400 focus:ring-2 focus:ring-coral-500/30"
                        onKeyDown={(e) => {
                          if (e.key === "Enter" && replyText.trim()) {
                            replyMutation.mutate({ discussionId: d.id, content: replyText });
                            setReplyText("");
                          }
                        }}
                      />
                      <Button
                        size="sm"
                        disabled={!replyText.trim()}
                        loading={replyMutation.isPending}
                        onClick={() => {
                          replyMutation.mutate({ discussionId: d.id, content: replyText });
                          setReplyText("");
                        }}
                      >
                        Reply
                      </Button>
                    </div>
                  </div>
                )}
              </article>
            ))}
          </div>
        </>
      )}
    </div>
  );
}
