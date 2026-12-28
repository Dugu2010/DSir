"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { leaderboard } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { PageHeader } from "@/components/ui/PageHeader";
import { Segmented } from "@/components/ui/Tabs";
import { StatStrip, Stat } from "@/components/ui/Stat";
import { PageLoader, EmptyState, ErrorState } from "@/components/ui/States";
import { Trophy, Medal, Crown } from "lucide-react";
import { cn, formatNumber } from "@/lib/utils";
import type { LeaderboardEntry } from "@/lib/types";

const periods = [
  { value: "daily", label: "Daily" },
  { value: "weekly", label: "Weekly" },
  { value: "monthly", label: "Monthly" },
  { value: "all_time", label: "All time" },
] as const;

export default function LeaderboardPage() {
  const { user } = useAuth();
  const [period, setPeriod] = useState<"daily" | "weekly" | "monthly" | "all_time">("weekly");

  const { data, isLoading, error, refetch } = useQuery({
    queryKey: ["leaderboard", period],
    queryFn: () => leaderboard.get(period),
  });
  const { data: myRank } = useQuery({
    queryKey: ["my-rank", period],
    queryFn: () => leaderboard.getMyRank(period),
  });

  return (
    <div className="mx-auto max-w-3xl space-y-6">
      <PageHeader
        title="Leaderboard"
        description="Top learners by XP earned. A little friendly push, nothing more."
      >
        <div className="mt-5">
          <Segmented ariaLabel="Time period" options={periods.map((p) => ({ value: p.value, label: p.label }))} value={period} onChange={(v) => setPeriod(v as typeof period)} />
        </div>
      </PageHeader>

      {isLoading ? (
        <PageLoader label="Loading leaderboard..." />
      ) : error || !data ? (
        <ErrorState title="Couldn't load leaderboard" description="Check your connection and try again." onRetry={() => refetch()} />
      ) : (
        <>
          <StatStrip className="sm:grid-cols-3">
            <Stat
              label="Your rank"
              value={myRank && myRank.rank > 0 ? `#${myRank.rank}` : "—"}
              className={myRank && myRank.rank > 0 ? "[&_p:nth-child(2)]:text-coral-700 dark:[&_p:nth-child(2)]:text-coral-400" : ""}
            />
            <Stat label="Your XP" value={myRank ? formatNumber(myRank.xp_earned) : "0"} hint={`This ${period === "all_time" ? "all-time list" : period.replace("ly", "")}`} />
            <Stat label="Learners ranked" value={data.length} />
          </StatStrip>

          {data.length === 0 ? (
            <EmptyState
              title="No rankings yet"
              description="Be the first on the board. Complete lessons and exercises to earn XP."
              icon={<Trophy className="h-5 w-5" />}
            />
          ) : (
            <div className="overflow-hidden rounded-2xl border border-border bg-surface">
              {data.map((entry: LeaderboardEntry) => {
                const isMe = entry.user_id === user?.id;
                return (
                  <div
                    key={entry.user_id}
                    className={cn(
                      "flex items-center gap-3 border-b border-border px-4 py-3 last:border-b-0 sm:gap-4 sm:px-5",
                      isMe && "bg-coral-500/[0.06] dark:bg-coral-500/10"
                    )}
                  >
                    <div className="flex w-7 flex-shrink-0 justify-center">
                      {entry.rank === 1 ? (
                        <Crown className="h-5 w-5 text-amber-500" aria-label="Rank 1" />
                      ) : entry.rank === 2 ? (
                        <Medal className="h-5 w-5 text-slate-400" aria-label="Rank 2" />
                      ) : entry.rank === 3 ? (
                        <Medal className="h-5 w-5 text-amber-700 dark:text-amber-600" aria-label="Rank 3" />
                      ) : (
                        <span className="text-sm tabular-nums text-ink-tertiary">{entry.rank}</span>
                      )}
                    </div>
                    <div
                      className="flex h-9 w-9 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-sm font-semibold text-coral-700 dark:text-coral-400"
                      aria-hidden="true"
                    >
                      {entry.display_name?.[0]?.toUpperCase() || "?"}
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="truncate text-sm font-medium text-ink">
                        {entry.display_name}
                        {isMe && <span className="ml-2 text-xs font-medium text-coral-700 dark:text-coral-400">(you)</span>}
                      </p>
                      <p className="text-xs text-ink-tertiary">Level {entry.current_level}</p>
                    </div>
                    <p className="flex-shrink-0 text-sm font-medium tabular-nums text-ink">{formatNumber(entry.xp_earned)} XP</p>
                  </div>
                );
              })}
            </div>
          )}
        </>
      )}
    </div>
  );
}
