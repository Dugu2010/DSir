"use client";

import Link from "next/link";
import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { useTheme } from "@/lib/theme";
import { courses as coursesApi } from "@/lib/api";
import { formatNumber } from "@/lib/utils";
import type { CourseListItem } from "@/lib/types";
import {
  GraduationCap, ArrowRight, Sun, Moon, Menu, X,
  CheckCircle2, Plus, BookOpen, Code2, Braces, Brain,
} from "lucide-react";

/* ─────────────────────────────────────────────────────────────────────────
   DSir Academy — editorial landing (dark-first).
   Catalog numbers and course cards come from the public courses API;
   nothing on this page is fabricated.
   ───────────────────────────────────────────────────────────────────────── */

const linkPrimary =
  "inline-flex h-12 items-center justify-center gap-2 rounded-full bg-coral-500 px-6 text-base font-medium text-white transition-colors hover:bg-coral-600 active:scale-[0.98]";
const linkSecondary =
  "inline-flex h-12 items-center justify-center gap-2 rounded-full border border-border bg-surface px-6 text-base font-medium text-ink transition-colors hover:border-coral-300 dark:hover:border-coral-500/40";
const linkGhost =
  "inline-flex h-9 items-center justify-center gap-2 rounded-full px-3.5 text-sm font-medium text-ink-secondary transition-colors hover:bg-surface-tertiary hover:text-ink dark:hover:bg-white/5";

const beliefs = [
  {
    title: "Begin with the fundamentals",
    desc: "Every path assumes nothing. Concepts are built slowly, one idea at a time, with instant feedback at every step.",
  },
  {
    title: "Practice beats passive watching",
    desc: "Lessons end where practice begins. You learn by solving, writing and explaining — with worked solutions for every question.",
  },
  {
    title: "Memory is engineered, not wished",
    desc: "Spaced-repetition revision brings back exactly what's due, so what you learn today is still there next month.",
  },
  {
    title: "AI is a coach, not a shortcut",
    desc: "Your tutor, reviewer and debugger work alongside you — explaining the why, never just the answer.",
  },
];

const faqs = [
  {
    q: "I'm new to Accountancy or coding. Is DSir for me?",
    a: "Yes. Every course begins from zero and assumes no prior knowledge. Lessons build concept by concept, practice is scaffolded with worked solutions, and the AI tutor is available around the clock when you get stuck.",
  },
  {
    q: "How does the AI tutor work?",
    a: "You get a tutor, reviewer and study coach. They answer in context with your lessons and notes, and they're designed to teach — not to hand you answers.",
  },
  {
    q: "Do I need to pay to start?",
    a: "No. Creating an account is free, and every course in the catalog is free to start.",
  },
  {
    q: "How much time do I need each week?",
    a: "As much as you can spare. Set a daily goal, keep a streak, and let the revision system schedule reviews around your timetable.",
  },
];

function courseIcon(course: CourseListItem) {
  const tags = course.skill_tags ?? [];
  if (tags.includes("JavaScript")) return Braces;
  if (tags.includes("Python")) return Code2;
  return BookOpen;
}

export default function LandingPage() {
  const { resolvedTheme, toggleTheme } = useTheme();
  const [mobileMenu, setMobileMenu] = useState(false);
  const [openFaq, setOpenFaq] = useState<number | null>(0);

  const { data: catalog } = useQuery({
    queryKey: ["public-courses"],
    queryFn: () => coursesApi.list({ size: "100", sort: "popular" }),
  });

  const catalogItems = catalog?.items ?? [];
  const catalogTotal = catalog?.total ?? 0;
  const catalogComplete = catalogItems.length >= catalogTotal;
  const freeCourses = catalogItems.filter((course) => course.is_free).length;
  const totalModules = catalogItems.reduce((sum, course) => sum + course.module_count, 0);
  const totalLessons = catalogItems.reduce((sum, course) => sum + course.lesson_count, 0);
  const programCards = catalogItems.slice(0, 4);
  const suffix = catalogComplete ? "" : "+";
  const catalogStats = [
    { value: formatNumber(catalogTotal), label: "Courses" },
    { value: `${formatNumber(totalModules)}${suffix}`, label: "Modules" },
    { value: `${formatNumber(totalLessons)}${suffix}`, label: "Lessons" },
    { value: `${formatNumber(freeCourses)}${suffix}`, label: "Free courses" },
  ];
  const freeLine = !catalog || catalogTotal === 0
    ? null
    : !catalogComplete
      ? `${formatNumber(catalogTotal)} courses in the catalog`
      : freeCourses === catalogTotal
        ? `All ${formatNumber(catalogTotal)} courses are free to start`
        : freeCourses > 0
          ? `${formatNumber(freeCourses)} of ${formatNumber(catalogTotal)} courses are free to start`
          : `${formatNumber(catalogTotal)} courses in the catalog`;

  return (
    <div className="min-h-screen bg-surface-secondary dark:bg-night-600 text-ink transition-colors duration-300">
      {/* ── Nav ─────────────────────────────────────────────────── */}
      <nav className="sticky top-0 z-50 bg-surface-secondary/85 dark:bg-night-600/85 backdrop-blur-xl border-b border-border dark:border-white/5">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2.5 group">
            <div className="h-8 w-8 rounded-lg bg-ink dark:bg-paper-50 border border-border dark:border-white/10 flex items-center justify-center">
              <GraduationCap className="h-4 w-4 text-coral-500" />
            </div>
            <span className="font-display font-bold text-xl tracking-tight text-ink">
              DSir <span className="font-mono text-[10px] uppercase tracking-eyebrow text-coral-500 align-middle ml-1">Academy</span>
            </span>
          </Link>

          {/* Desktop nav */}
          <div className="hidden sm:flex items-center gap-1">
            <button
              onClick={toggleTheme}
              className="p-4 rounded-lg hover:bg-surface-tertiary dark:hover:bg-white/5 text-ink-secondary transition-colors"
              title={resolvedTheme === "dark" ? "Light mode" : "Dark mode"}
              aria-label={resolvedTheme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
            >
              {resolvedTheme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <Link href="/courses" className={`hidden md:inline-flex ${linkGhost}`}>
              Courses
            </Link>
            <Link href="/login" className={linkGhost}>
              Sign In
            </Link>
            <Link href="/signup" className="inline-flex h-9 items-center justify-center rounded-full bg-coral-500 px-4 text-sm font-medium text-white transition-colors hover:bg-coral-600">
              Sign Up
            </Link>
          </div>

          {/* Mobile controls */}
          <div className="flex sm:hidden items-center gap-1">
            <button
              onClick={toggleTheme}
              className="p-2 rounded-lg hover:bg-surface-tertiary dark:hover:bg-white/5 text-ink-secondary"
              title={resolvedTheme === "dark" ? "Light mode" : "Dark mode"}
              aria-label={resolvedTheme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
            >
              {resolvedTheme === "dark" ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
            </button>
            <button
              onClick={() => setMobileMenu(!mobileMenu)}
              className="p-4 rounded-lg hover:bg-surface-tertiary dark:hover:bg-white/5"
              aria-expanded={mobileMenu}
              aria-controls="mobile-menu"
              aria-label="Toggle navigation menu"
            >
              {mobileMenu ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </button>
          </div>
        </div>

        {/* Mobile menu */}
        {mobileMenu && (
          <div id="mobile-menu" className="animate-slide-down space-y-2 border-t border-border bg-surface p-4 sm:hidden">
            <Link href="/courses" className={`${linkGhost} w-full`} onClick={() => setMobileMenu(false)}>
              Browse Courses
            </Link>
            <Link href="/login" className={`${linkGhost} w-full`} onClick={() => setMobileMenu(false)}>
              Sign In
            </Link>
            <Link
              href="/signup"
              className="inline-flex h-10 w-full items-center justify-center rounded-full bg-coral-500 px-4 text-sm font-medium text-white transition-colors hover:bg-coral-600"
              onClick={() => setMobileMenu(false)}
            >
              Sign Up
            </Link>
          </div>
        )}
      </nav>

      {/* ── Hero ────────────────────────────────────────────────── */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 pt-16 sm:pt-24 pb-16 sm:pb-24">
        <div className="grid lg:grid-cols-[1.05fr_0.95fr] gap-12 lg:gap-16 items-center">
          <div className="min-w-0">
            <p className="eyebrow mb-6 animate-fade-in">A calm study app for Class 11 CBSE</p>
            <h1 className="font-display text-4xl font-medium leading-[1.05] tracking-tight text-ink sm:text-6xl">
              Learn it properly, <br className="hidden sm:block" />
              <em className="font-medium italic">score</em>{" "}
              <span className="highlight-coral">higher</span>.
            </h1>
            <p className="mt-6 max-w-xl text-base leading-relaxed text-ink-secondary sm:mt-8 sm:text-lg">
              Accountancy, Business Studies, Economics, English Core and Computer Science — with
              clear notes, guided practice, flashcards and an AI tutor. Open Today, do the next
              useful thing, and stop for the day. No infinite library.
            </p>
            <div className="mt-8 flex flex-col items-stretch gap-3 sm:mt-10 sm:flex-row sm:items-center sm:gap-4">
              <Link href="/signup" className={linkPrimary}>
                Start Learning <ArrowRight className="h-5 w-5" aria-hidden="true" />
              </Link>
              <Link href="/courses" className={linkSecondary}>
                Browse Courses
              </Link>
            </div>
            {freeLine && (
              <div className="mt-6 flex items-center gap-2 text-sm text-ink-tertiary">
                <CheckCircle2 className="h-4 w-4 text-coral-500" />
                {freeLine}
              </div>
            )}
          </div>

          {/* Kernel preview panel */}
          <div className="relative min-w-0">
            <div className="rounded-xl border border-border dark:border-white/10 bg-surface dark:bg-night-500 overflow-hidden">
              <div className="flex items-center justify-between px-4 py-2.5 border-b border-border dark:border-white/10 bg-surface-secondary dark:bg-night-600/60">
                <div className="flex items-center gap-2.5 min-w-0">
                  <span className="flex gap-1.5 flex-shrink-0" aria-hidden="true">
                    <span className="h-2 w-2 rounded-full bg-ink-tertiary/40" />
                    <span className="h-2 w-2 rounded-full bg-ink-tertiary/40" />
                    <span className="h-2 w-2 rounded-full bg-ink-tertiary/40" />
                  </span>
                  <span className="font-mono text-[10px] text-ink-tertiary truncate">computer-science / lesson-01.py</span>
                </div>
                <span className="flex items-center gap-1.5 font-mono text-[9px] uppercase tracking-wide text-emerald-600 dark:text-emerald-400 flex-shrink-0">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500" aria-hidden="true" /> Lesson preview
                </span>
              </div>
              <pre className="p-4 text-[11px] sm:text-xs leading-relaxed font-mono overflow-x-auto text-ink-secondary">
                <code>
                  <span className="text-ink-tertiary select-none">01  </span><span className="text-ink-tertiary"># Lesson 1 — Your first Python program</span>{"\n"}
                  <span className="text-ink-tertiary select-none">02  </span>name = <span className="text-emerald-600 dark:text-emerald-400">&quot;world&quot;</span>{"\n"}
                  <span className="text-ink-tertiary select-none">03  </span>greeting = <span className="text-emerald-600 dark:text-emerald-400">&quot;Hello, &quot;</span> + name{"\n"}
                  <span className="text-ink-tertiary select-none">04  </span>{"\n"}
                  <span className="text-ink-tertiary select-none">05  </span><span className="text-sky-600 dark:text-sky-400">print</span>(greeting){"\n"}
                  <span className="text-ink-tertiary select-none">06  </span>{"\n"}
                  <span className="text-ink-tertiary select-none">07  </span><span className="text-violet-600 dark:text-violet-400">for</span> step <span className="text-violet-600 dark:text-violet-400">in</span> [<span className="text-emerald-600 dark:text-emerald-400">&quot;learn&quot;</span>, <span className="text-emerald-600 dark:text-emerald-400">&quot;practice&quot;</span>, <span className="text-emerald-600 dark:text-emerald-400">&quot;revise&quot;</span>]:{"\n"}
                  <span className="text-ink-tertiary select-none">08  </span>{"    "}<span className="text-sky-600 dark:text-sky-400">print</span>(step)
                </code>
              </pre>
              <div className="flex items-center justify-between px-4 py-2.5 border-t border-border dark:border-white/10 bg-surface-secondary dark:bg-night-600/60 font-mono text-[9px] uppercase tracking-wide">
                <span className="text-emerald-600 dark:text-emerald-400">Computer Science · Lesson 01</span>
                <span className="text-ink-tertiary">Beginner friendly</span>
              </div>
            </div>
            <div className="mt-3 rounded-lg border border-border dark:border-white/10 bg-surface dark:bg-night-500 px-4 py-3 flex items-center gap-3">
              <span className="h-7 w-7 rounded-md bg-coral-500/10 border border-coral-500/30 flex items-center justify-center flex-shrink-0">
                <Brain className="h-3.5 w-3.5 text-coral-600 dark:text-coral-400" aria-hidden="true" />
              </span>
              <div className="min-w-0">
                <p className="font-mono text-[9px] uppercase tracking-wide text-ink-tertiary">AI tutor · included with every course</p>
                <p className="text-xs text-ink-secondary truncate">Ask questions, check reasoning and revise in context.</p>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ── Catalog stats ───────────────────────────────────────── */}
      {catalog && catalogTotal > 0 && (
        <section className="border-y border-border dark:border-white/5">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-14">
            <div className="grid grid-cols-2 md:grid-cols-4 gap-8 sm:gap-10">
              {catalogStats.map((stat) => (
                <div key={stat.label}>
                  <div className="font-display text-3xl sm:text-4xl font-semibold text-ink">{stat.value}</div>
                  <div className="mt-1.5 text-xs sm:text-sm font-mono uppercase tracking-eyebrow text-ink-tertiary">
                    {stat.label}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* ── Catalog ─────────────────────────────────────────────── */}
      {catalog && programCards.length > 0 && (
        <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
          <div className="grid lg:grid-cols-[1fr_2fr] gap-10 lg:gap-16">
            <div className="lg:sticky lg:top-24 lg:self-start">
              <p className="eyebrow mb-4">The course catalog</p>
              <h2 className="font-display text-3xl sm:text-4xl font-medium text-ink tracking-tight">
                A focused path, <em className="italic text-coral-600 dark:text-coral-400">not</em> an infinite library.
              </h2>
              <p className="mt-4 text-ink-secondary leading-relaxed">
                Every course is a finite sequence of modules, lessons and exercises —
                with a clear start, middle, and end.
              </p>
              <Link
                href="/courses"
                className="mt-6 inline-flex h-10 items-center gap-2 rounded-full border border-coral-500/60 px-4 text-sm font-medium text-coral-700 transition-colors hover:bg-coral-500/10 dark:text-coral-400"
              >
                Explore the full catalog <ArrowRight className="h-4 w-4" aria-hidden="true" />
              </Link>
            </div>

            <div className="grid sm:grid-cols-2 gap-4">
              {programCards.map((course) => {
                const Icon = courseIcon(course);
                return (
                  <Link
                    key={course.id}
                    href={`/courses/${course.slug}`}
                    className="group rounded-2xl border border-border bg-surface p-6 transition-colors hover:border-coral-300 dark:hover:border-coral-500/40"
                  >
                    <div className="mb-4">
                      <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-coral-500/10">
                        <Icon className="h-5 w-5 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                      </span>
                    </div>
                    <h3 className="font-display text-xl font-medium text-ink">{course.title}</h3>
                    <p className="mt-2 text-sm text-ink-secondary leading-relaxed">{course.description}</p>
                    <div className="mt-4 pt-4 border-t border-border dark:border-white/10 flex items-center justify-between">
                      <p className="font-mono text-[10px] uppercase tracking-wide text-ink-tertiary">
                        {course.lesson_count} lessons · {course.module_count} modules
                      </p>
                      <ArrowRight className="h-3.5 w-3.5 text-coral-600 dark:text-coral-400 group-hover:translate-x-0.5 transition-transform" aria-hidden="true" />
                    </div>
                  </Link>
                );
              })}
            </div>
          </div>
        </section>
      )}

      {/* ── What we believe ─────────────────────────────────────── */}
      <section className="border-y border-border dark:border-white/5 bg-surface dark:bg-night-500/40">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
          <div className="max-w-2xl mb-12 sm:mb-16">
            <p className="eyebrow mb-4">How DSir works</p>
            <h2 className="font-display text-3xl sm:text-4xl font-medium text-ink tracking-tight">
              Four principles behind <span className="highlight-coral">every lesson</span>.
            </h2>
          </div>
          <div className="grid sm:grid-cols-2 gap-x-10 gap-y-10">
            {beliefs.map((b, i) => (
              <div key={b.title} className="flex gap-5">
                <span className="font-mono text-sm text-coral-500 pt-1">
                  {String(i + 1).padStart(2, "0")}
                </span>
                <div>
                  <h3 className="font-display text-lg font-semibold text-ink">{b.title}</h3>
                  <p className="mt-1.5 text-sm text-ink-secondary leading-relaxed">{b.desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ── FAQ ─────────────────────────────────────────────────── */}
      <section className="border-t border-border dark:border-white/5 bg-surface dark:bg-night-500/40">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
          <p className="eyebrow mb-4 text-center">Common questions</p>
          <h2 className="font-display text-3xl sm:text-4xl font-medium text-ink tracking-tight text-center mb-12 sm:mb-16">
            Questions, answered.
          </h2>
          <div className="space-y-3">
            {faqs.map((faq, i) => {
              const isOpen = openFaq === i;
              return (
                <div key={faq.q} className="rounded-2xl border border-border bg-surface">
                  <button
                    onClick={() => setOpenFaq(isOpen ? null : i)}
                    aria-expanded={isOpen}
                    aria-controls={`faq-answer-${i}`}
                    className="w-full flex items-center justify-between gap-4 px-5 sm:px-6 py-4 sm:py-5 text-left"
                  >
                    <span className="font-display text-base sm:text-lg font-semibold text-ink">{faq.q}</span>
                    <Plus className={`h-5 w-5 text-coral-500 flex-shrink-0 transition-transform duration-200 ${isOpen ? "rotate-45" : ""}`} aria-hidden="true" />
                  </button>
                  {isOpen && (
                    <div id={`faq-answer-${i}`} className="px-5 sm:px-6 pb-5 -mt-1 animate-fade-in">
                      <p className="text-sm text-ink-secondary leading-relaxed">{faq.a}</p>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* ── CTA ─────────────────────────────────────────────────── */}
      <section className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28">
        <div className="relative overflow-hidden rounded-3xl border border-border bg-ink px-6 py-14 text-center dark:border-white/10 dark:bg-night-500 sm:py-20">
          <h2 className="font-display text-3xl font-medium tracking-tight text-paper-50 dark:text-ink sm:text-5xl">
            Start learning <em className="italic text-coral-400">today</em>.
          </h2>
          <p className="mx-auto mt-4 max-w-xl text-base text-paper-50/70 dark:text-ink-secondary sm:text-lg">
            Create a free account and finish your first lesson in minutes. No setup, no credit card.
          </p>
          <div className="mt-8 flex flex-col items-stretch justify-center gap-3 sm:flex-row sm:items-center sm:gap-4">
            <Link href="/signup" className={linkPrimary}>
              Start Learning <ArrowRight className="h-5 w-5" aria-hidden="true" />
            </Link>
            <Link
              href="/courses"
              className="inline-flex h-12 items-center justify-center gap-2 rounded-full border border-white/15 bg-white/5 px-6 text-base font-medium text-paper-50 transition-colors hover:bg-white/10 dark:border-border dark:text-ink"
            >
              Browse Courses
            </Link>
          </div>
        </div>
      </section>

      {/* ── Footer ──────────────────────────────────────────────── */}
      <footer className="border-t border-border dark:border-white/5 py-10 sm:py-14">
        <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-6">
            <div className="flex items-center gap-2.5">
              <GraduationCap className="h-5 w-5 text-coral-500" aria-hidden="true" />
              <span className="font-display font-bold text-lg text-ink">DSir Academy</span>
            </div>
            <div className="flex flex-wrap gap-x-8 gap-y-2 text-sm text-ink-tertiary">
              <Link href="/courses" className="px-3 py-4 rounded text-base hover:text-coral-600 dark:hover:text-coral-400 transition-colors">Courses</Link>
              <Link href="/practice" className="px-3 py-4 rounded text-base hover:text-coral-600 dark:hover:text-coral-400 transition-colors">Practice</Link>
              <Link href="/login" className="px-3 py-4 rounded text-base hover:text-coral-600 dark:hover:text-coral-400 transition-colors">Sign In</Link>
              <Link href="/signup" className="px-3 py-4 rounded text-base hover:text-coral-600 dark:hover:text-coral-400 transition-colors">Sign Up</Link>
            </div>
          </div>
          <div className="mt-8 pt-6 border-t border-border dark:border-white/5 flex flex-col sm:flex-row items-center justify-between gap-3">
            <p className="text-sm text-ink-tertiary">
              © {new Date().getFullYear()} DSir. Built for learners everywhere.
            </p>
            <p className="font-mono text-2xs uppercase tracking-eyebrow text-ink-tertiary">
              Begun · Not finished
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
