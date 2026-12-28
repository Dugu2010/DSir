import {
  BookOpen, Briefcase, Calculator, Cpu, PenLine, TrendingUp,
  type LucideIcon,
} from "lucide-react";

export interface SubjectMeta {
  /** Subject name used on covers and compact labels. */
  label: string;
  icon: LucideIcon;
  /** Soft tint for icon chips (light + dark). */
  iconTint: string;
  /** Quiet cover band for course cards and headers. */
  band: string;
  /** Accent text colour for small labels. */
  accentText: string;
}

const SUBJECTS: Array<{ match: RegExp; meta: SubjectMeta }> = [
  {
    match: /account/i,
    meta: {
      label: "Accountancy",
      icon: Calculator,
      iconTint: "bg-amber-500/10 text-amber-700 dark:text-amber-300",
      band: "bg-amber-50/80 dark:bg-amber-500/[0.07]",
      accentText: "text-amber-700 dark:text-amber-300",
    },
  },
  {
    match: /business/i,
    meta: {
      label: "Business Studies",
      icon: Briefcase,
      iconTint: "bg-sky-500/10 text-sky-700 dark:text-sky-300",
      band: "bg-sky-50/80 dark:bg-sky-500/[0.07]",
      accentText: "text-sky-700 dark:text-sky-300",
    },
  },
  {
    match: /econom/i,
    meta: {
      label: "Economics",
      icon: TrendingUp,
      iconTint: "bg-emerald-500/10 text-emerald-700 dark:text-emerald-300",
      band: "bg-emerald-50/80 dark:bg-emerald-500/[0.07]",
      accentText: "text-emerald-700 dark:text-emerald-300",
    },
  },
  {
    match: /english/i,
    meta: {
      label: "English Core",
      icon: PenLine,
      iconTint: "bg-rose-500/10 text-rose-700 dark:text-rose-300",
      band: "bg-rose-50/80 dark:bg-rose-500/[0.07]",
      accentText: "text-rose-700 dark:text-rose-300",
    },
  },
  {
    match: /computer|python|programming/i,
    meta: {
      label: "Computer Science",
      icon: Cpu,
      iconTint: "bg-violet-500/10 text-violet-700 dark:text-violet-300",
      band: "bg-violet-50/80 dark:bg-violet-500/[0.07]",
      accentText: "text-violet-700 dark:text-violet-300",
    },
  },
];

const FALLBACK: SubjectMeta = {
  label: "Subject",
  icon: BookOpen,
  iconTint: "bg-coral-500/10 text-coral-700 dark:text-coral-400",
  band: "bg-coral-50/80 dark:bg-coral-500/[0.07]",
  accentText: "text-coral-700 dark:text-coral-400",
};

/** Pick a calm subject identity for a course slug or title. */
export function subjectMeta(slug?: string | null, title?: string | null): SubjectMeta {
  const haystack = `${slug ?? ""} ${title ?? ""}`;
  for (const entry of SUBJECTS) {
    if (entry.match.test(haystack)) return entry.meta;
  }
  return FALLBACK;
}
