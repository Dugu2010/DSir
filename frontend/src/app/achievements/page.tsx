"use client";

import { useQuery } from "@tanstack/react-query";
import { users } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatStrip, Stat } from "@/components/ui/Stat";
import { PageLoader, ErrorState } from "@/components/ui/States";
import { Star, Lock, Zap, Award } from "lucide-react";
import { cn, formatDate } from "@/lib/utils";
import type { Achievement } from "@/lib/types";

const categoryLabel: Record<string, string> = {
  learning: "Learning",
  practice: "Practice",
  streak: "Streak",
  social: "Social",
  milestone: "Milestone",
  special: "Special",
};

export default function AchievementsPage() {
  const { data, isLoading, error, refetch } = useQuery<Achievement[]>({
    queryKey: ["achievements"],
    queryFn: () => users.getAchievements(),
  });

  if (isLoading) return <PageLoader label="Loading achievements..." />;
  if (error || !data) {
    return (
      <ErrorState
        title="Failed to load achievements"
        description="Could not connect to the server. Check your connection and try again."
        onRetry={() => refetch()}
      />
    );
  }

  const unlocked = data.filter((a) => a.unlocked_at);
  const unlockedCount = unlocked.length;
  const xpUnlocked = unlocked.reduce((sum, a) => sum + a.xp_reward, 0);
  const progress = data.length ? Math.round((unlockedCount / data.length) * 100) : 0;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <PageHeader
        title="Achievements"
        description="Badges you unlock as you learn, practise and finish work. One badge at a time."
      >
        <div className="mt-5">
          <div className="mb-1.5 flex items-center justify-between text-xs text-ink-tertiary">
            <span>
              {unlockedCount} of {data.length} unlocked
            </span>
            <span className="tabular-nums">{progress}%</span>
          </div>
          <div className="h-1.5 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
            <div className="h-full rounded-full bg-coral-500 transition-all" style={{ width: `${progress}%` }} />
          </div>
        </div>
      </PageHeader>

      <StatStrip className="grid-cols-2 sm:grid-cols-4">
        <Stat label="Unlocked" value={unlockedCount} icon={<Award className="h-3.5 w-3.5" />} />
        <Stat label="Locked" value={data.length - unlockedCount} />
        <Stat label="Total badges" value={data.length} />
        <Stat label="XP from badges" value={xpUnlocked} />
      </StatStrip>

      <div className="grid gap-3 sm:grid-cols-2">
        {data.map((ach) => {
          const isUnlocked = !!ach.unlocked_at;
          return (
            <Card key={ach.id} padding="md" className={cn("h-full", !isUnlocked && "bg-surface-secondary/60 dark:bg-white/[0.02]")}>
              <div className="flex items-start gap-3.5">
                <div
                  className={cn(
                    "flex h-12 w-12 flex-shrink-0 items-center justify-center rounded-2xl border text-2xl",
                    isUnlocked
                      ? "border-amber-300/60 bg-amber-500/10 dark:border-amber-500/25"
                      : "border-border bg-surface-tertiary text-ink-tertiary opacity-60 grayscale"
                  )}
                  aria-hidden="true"
                >
                  {ach.icon}
                </div>
                <div className="min-w-0 flex-1">
                  <div className="flex items-center gap-2">
                    <h2 className={cn("font-display text-base font-medium leading-snug", isUnlocked ? "text-ink" : "text-ink-secondary")}>
                      {ach.name}
                    </h2>
                    {isUnlocked ? (
                      <Star className="h-3.5 w-3.5 flex-shrink-0 fill-amber-400 text-amber-400" aria-label="Unlocked" />
                    ) : (
                      <Lock className="h-3.5 w-3.5 flex-shrink-0 text-ink-tertiary" aria-label="Locked" />
                    )}
                  </div>
                  <p className="mt-0.5 text-sm leading-relaxed text-ink-secondary">{ach.description}</p>
                  <div className="mt-2.5 flex flex-wrap items-center gap-x-3 gap-y-1.5">
                    <Badge size="sm" variant="outline">
                      {categoryLabel[ach.category] || ach.category}
                    </Badge>
                    <span className="flex items-center gap-1 text-xs text-ink-tertiary">
                      <Zap className="h-3 w-3 text-amber-500" aria-hidden="true" /> {ach.xp_reward} XP
                    </span>
                    {isUnlocked && ach.unlocked_at && (
                      <span className="ml-auto text-xs text-ink-tertiary">Unlocked {formatDate(ach.unlocked_at)}</span>
                    )}
                  </div>
                </div>
              </div>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
