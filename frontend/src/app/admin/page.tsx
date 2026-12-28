"use client";

import Link from "next/link";
import { useAuth } from "@/lib/auth";
import { useRouter } from "next/navigation";
import { useEffect } from "react";
import { useQuery } from "@tanstack/react-query";
import { admin as adminApi } from "@/lib/api";
import { formatNumber } from "@/lib/utils";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatStrip, Stat } from "@/components/ui/Stat";
import {
  Sparkles, Users, ArrowRight, Shield, Layers, GraduationCap,
  CheckCircle2, CalendarDays, Activity, Loader2,
} from "lucide-react";

interface AdminStats {
  total_users: number;
  total_courses: number;
  total_enrollments: number;
  total_completions: number;
  active_today: number;
  new_users_week: number;
}

const tools = [
  {
    title: "AI Import",
    desc: "Generate courses and lessons with AI.",
    href: "/admin/ai",
    icon: Sparkles,
  },
];

export default function AdminPage() {
  const { user, isLoading } = useAuth();
  const router = useRouter();
  const isAdmin = user?.role === "admin" || user?.role === "superadmin";

  useEffect(() => {
    if (!isLoading && !isAdmin) {
      router.replace("/login?redirect=/admin");
    }
  }, [isLoading, isAdmin, router]);

  const { data: stats, isLoading: statsLoading, isError: statsError } = useQuery<AdminStats>({
    queryKey: ["admin-dashboard"],
    queryFn: () => adminApi.getDashboard(),
    enabled: !isLoading && isAdmin,
  });

  if (isLoading) {
    return (
      <div className="flex min-h-[50vh] items-center justify-center">
        <Loader2 className="h-6 w-6 animate-spin text-coral-500" aria-label="Loading" />
      </div>
    );
  }

  if (!user || !isAdmin) return null;

  const overview = [
    { label: "Users", value: stats?.total_users, icon: Users },
    { label: "Courses", value: stats?.total_courses, icon: Layers },
    { label: "Enrollments", value: stats?.total_enrollments, icon: GraduationCap },
    { label: "Completions", value: stats?.total_completions, icon: CheckCircle2 },
    { label: "Active today", value: stats?.active_today, icon: Activity },
    { label: "New users · 7 days", value: stats?.new_users_week, icon: CalendarDays },
  ];

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <PageHeader
        title="Admin"
        description="Live platform numbers and content tools. Only administrators can open this page."
        eyebrow="Administration"
      />

      <StatStrip className="grid-cols-2 sm:grid-cols-3">
        {overview.map((item) => {
          const Icon = item.icon;
          return (
            <Stat
              key={item.label}
              label={item.label}
              icon={<Icon className="h-3.5 w-3.5" />}
              value={
                statsLoading ? (
                  <span className="inline-block h-7 w-14 animate-pulse rounded bg-surface-tertiary dark:bg-white/10" aria-hidden="true" />
                ) : statsError || item.value === undefined ? (
                  "—"
                ) : (
                  formatNumber(item.value)
                )
              }
            />
          );
        })}
      </StatStrip>

      <section aria-labelledby="tools-heading">
        <h2 id="tools-heading" className="mb-3 font-display text-lg font-medium text-ink">Tools</h2>
        <div className="grid gap-3 sm:grid-cols-2">
          {tools.map((tool) => (
            <Link
              key={tool.href}
              href={tool.href}
              className="group rounded-2xl border border-border bg-surface p-5 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
            >
              <div className="flex items-center justify-between">
                <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                  <tool.icon className="h-5 w-5" />
                </span>
                <ArrowRight className="h-4 w-4 text-ink-tertiary transition-transform group-hover:translate-x-0.5 group-hover:text-coral-600 dark:group-hover:text-coral-400" aria-hidden="true" />
              </div>
              <h3 className="mt-3.5 font-display text-lg font-medium text-ink">{tool.title}</h3>
              <p className="mt-1 text-sm text-ink-secondary">{tool.desc}</p>
            </Link>
          ))}
        </div>
      </section>

      <div className="flex items-start gap-3 rounded-2xl border border-border bg-surface p-5">
        <Shield className="mt-0.5 h-4 w-4 flex-shrink-0 text-ink-tertiary" aria-hidden="true" />
        <p className="text-sm leading-relaxed text-ink-secondary">
          Signed in as <span className="font-medium text-ink">{user.display_name || user.username}</span> with administrator access.
          Use AI Import to generate new courses from a topic description.
        </p>
      </div>
    </div>
  );
}
