"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth";
import { Badge } from "@/components/ui/Badge";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatStrip, Stat } from "@/components/ui/Stat";
import { PageLoader } from "@/components/ui/States";
import { useQuery } from "@tanstack/react-query";
import { users } from "@/lib/api";
import { formatNumber, formatDate, levelProgress } from "@/lib/utils";
import {
  User, Mail, Calendar, Award, BookOpen, Code2, Flame, Trophy,
  Settings, ArrowRight, FolderKanban,
} from "lucide-react";

const dossierLinks = [
  { href: "/profile/certificates", label: "Certificates", desc: "Your earned certificates", icon: Award },
  { href: "/achievements", label: "Achievements", desc: "Badges you have unlocked", icon: Trophy },
  { href: "/settings", label: "Settings", desc: "Account and study preferences", icon: Settings },
];

export default function ProfilePage() {
  const { user } = useAuth();

  const { data: stats } = useQuery({
    queryKey: ["user-stats"],
    queryFn: () => users.getStats(),
    enabled: !!user,
  });

  if (!user) return <PageLoader />;

  const progress = stats ? levelProgress(stats.total_xp, stats.current_level) : 0;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <PageHeader title="Profile" description="Your account, level and learning record." />

      <section className="rounded-2xl border border-border bg-surface p-5 sm:p-6">
        <div className="flex flex-col gap-5 sm:flex-row sm:items-center">
          <div
            className="flex h-16 w-16 flex-shrink-0 items-center justify-center rounded-2xl bg-coral-500/10 font-display text-2xl font-medium text-coral-700 dark:text-coral-400"
            aria-hidden="true"
          >
            {user.display_name?.[0]?.toUpperCase() || "U"}
          </div>
          <div className="min-w-0 flex-1">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="font-display text-2xl font-medium tracking-tight text-ink sm:text-3xl">{user.display_name}</h2>
              {stats && (
                <span className="rounded-full bg-coral-500/10 px-2.5 py-1 text-xs font-semibold tabular-nums text-coral-700 dark:text-coral-400">
                  Level {stats.current_level}
                </span>
              )}
            </div>
            <p className="mt-1 break-all text-sm text-ink-tertiary">
              @{user.username} · {user.email}
            </p>
            <div className="mt-2.5 flex flex-wrap items-center gap-3">
              <Badge variant="outline" size="sm">{user.role}</Badge>
              <span className="flex items-center gap-1 text-xs text-ink-tertiary">
                <Calendar className="h-3.5 w-3.5" aria-hidden="true" /> Joined {formatDate(user.created_at)}
              </span>
            </div>
          </div>
        </div>

        {stats && (
          <div className="mt-6">
            <div className="mb-1.5 flex flex-wrap items-center justify-between gap-2 text-xs text-ink-tertiary">
              <span>Level {stats.current_level} · {progress}% to the next level</span>
              <span className="tabular-nums">{formatNumber(stats.total_xp)} XP total</span>
            </div>
            <div className="h-1.5 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
              <div className="h-full rounded-full bg-coral-500 transition-all" style={{ width: `${progress}%` }} />
            </div>
          </div>
        )}
      </section>

      {stats && (
        <StatStrip className="grid-cols-2 sm:grid-cols-4">
          <Stat label="Lessons done" value={stats.lessons_completed} icon={<BookOpen className="h-3.5 w-3.5" />} />
          <Stat label="Exercises solved" value={stats.exercises_completed} icon={<Code2 className="h-3.5 w-3.5" />} />
          <Stat label="Projects done" value={stats.projects_completed} icon={<FolderKanban className="h-3.5 w-3.5" />} />
          <Stat label="Longest streak" value={`${stats.longest_streak}d`} icon={<Flame className="h-3.5 w-3.5" />} />
        </StatStrip>
      )}

      <div className="grid gap-3 sm:grid-cols-3">
        {dossierLinks.map((link) => (
          <Link
            key={link.href}
            href={link.href}
            className="group rounded-2xl border border-border bg-surface p-5 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
          >
            <div className="flex items-center justify-between">
              <link.icon className="h-5 w-5 text-coral-700 dark:text-coral-400" aria-hidden="true" />
              <ArrowRight className="h-4 w-4 text-ink-tertiary transition-colors group-hover:text-coral-700 dark:group-hover:text-coral-400" aria-hidden="true" />
            </div>
            <p className="mt-3.5 font-display text-base font-medium text-ink">{link.label}</p>
            <p className="mt-0.5 text-xs text-ink-tertiary">{link.desc}</p>
          </Link>
        ))}
      </div>

      <section aria-labelledby="account-heading">
        <h2 id="account-heading" className="mb-3 font-display text-lg font-medium text-ink">Account details</h2>
        <div className="overflow-hidden rounded-2xl border border-border bg-surface">
          <dl className="divide-y divide-border text-sm">
            <div className="flex items-center justify-between gap-4 px-5 py-3.5">
              <dt className="flex items-center gap-2 text-ink-tertiary"><Mail className="h-4 w-4" aria-hidden="true" /> Email</dt>
              <dd className="break-all text-right text-ink">{user.email}</dd>
            </div>
            <div className="flex items-center justify-between gap-4 px-5 py-3.5">
              <dt className="flex items-center gap-2 text-ink-tertiary"><User className="h-4 w-4" aria-hidden="true" /> Username</dt>
              <dd className="text-right text-ink">@{user.username}</dd>
            </div>
            <div className="flex items-center justify-between gap-4 px-5 py-3.5">
              <dt className="flex items-center gap-2 text-ink-tertiary"><Calendar className="h-4 w-4" aria-hidden="true" /> Joined</dt>
              <dd className="text-right text-ink">{formatDate(user.created_at)}</dd>
            </div>
            <div className="flex items-center justify-between gap-4 px-5 py-3.5">
              <dt className="flex items-center gap-2 text-ink-tertiary"><Award className="h-4 w-4" aria-hidden="true" /> Role</dt>
              <dd><Badge variant={user.role === "student" ? "default" : "info"}>{user.role}</Badge></dd>
            </div>
          </dl>
        </div>
      </section>
    </div>
  );
}
