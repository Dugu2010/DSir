"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { users } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import { Bell, CheckCheck, Trophy, BookOpen, Flame, Info } from "lucide-react";
import { cn } from "@/lib/utils";
import toast from "react-hot-toast";

const iconMap: Record<string, React.ElementType> = {
  achievement: Trophy,
  course: BookOpen,
  streak: Flame,
  system: Info,
  reminder: Bell,
};

export default function NotificationsPage() {
  const queryClient = useQueryClient();

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["notifications"],
    queryFn: () => users.getNotifications(1),
  });

  const readAllMutation = useMutation({
    mutationFn: () => users.markAllNotificationsRead(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["notifications"] });
      toast.success("All marked as read");
    },
  });

  const markReadMutation = useMutation({
    mutationFn: (id: string) => users.markNotificationRead(id),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["notifications"] }),
  });

  const notifications = data?.items || [];
  const unreadCount = notifications.filter((n: { is_read: boolean }) => !n.is_read).length;

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader
        title="Notifications"
        description={
          unreadCount > 0
            ? `${unreadCount} new ${unreadCount === 1 ? "update" : "updates"} about your progress and activity.`
            : "Updates about your progress and activity."
        }
        actions={
          notifications.length > 0 ? (
            <Button
              variant="outline"
              size="sm"
              onClick={() => readAllMutation.mutate()}
              loading={readAllMutation.isPending}
              disabled={unreadCount === 0}
              leftIcon={<CheckCheck className="h-4 w-4" />}
            >
              Mark all read
            </Button>
          ) : undefined
        }
      />

      {isLoading ? (
        <PageLoader />
      ) : error ? (
        <ErrorState title="Couldn't load notifications" description="Check your connection and try again." onRetry={() => refetch()} />
      ) : notifications.length > 0 ? (
        <ul className="space-y-2">
          {notifications.map((n: { id: string; type: string; title: string; body: string | null; is_read: boolean; created_at: string }) => {
            const Icon = iconMap[n.type] || Info;
            return (
              <li key={n.id}>
                <button
                  type="button"
                  onClick={!n.is_read ? () => markReadMutation.mutate(n.id) : undefined}
                  disabled={n.is_read}
                  className={cn(
                    "flex w-full items-start gap-3 rounded-2xl border p-4 text-left transition-colors sm:p-5",
                    !n.is_read
                      ? "cursor-pointer border-coral-300/60 bg-coral-500/[0.05] hover:bg-coral-500/[0.09] dark:border-coral-500/30"
                      : "cursor-default border-border bg-surface"
                  )}
                >
                  <span
                    className={cn(
                      "flex h-10 w-10 flex-shrink-0 items-center justify-center rounded-xl",
                      !n.is_read
                        ? "bg-coral-500/12 text-coral-700 dark:text-coral-400"
                        : "bg-surface-tertiary text-ink-tertiary"
                    )}
                    aria-hidden="true"
                  >
                    <Icon className="h-5 w-5" />
                  </span>
                  <span className="min-w-0 flex-1">
                    <span className="flex items-center gap-2">
                      <span className={cn("text-sm text-ink", !n.is_read && "font-semibold")}>{n.title}</span>
                      {!n.is_read && <span className="h-2 w-2 flex-shrink-0 rounded-full bg-coral-500" aria-label="Unread" />}
                    </span>
                    {n.body && <span className="mt-0.5 block text-sm leading-relaxed text-ink-secondary">{n.body}</span>}
                    <span className="mt-1.5 block text-xs text-ink-tertiary">
                      {new Date(n.created_at).toLocaleDateString("en-US", {
                        month: "short",
                        day: "numeric",
                        hour: "2-digit",
                        minute: "2-digit",
                      })}
                    </span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      ) : (
        <EmptyState
          icon={<Bell className="h-5 w-5" />}
          title="No notifications yet"
          description="You will get updates here about your learning progress and achievements."
        />
      )}
    </div>
  );
}
