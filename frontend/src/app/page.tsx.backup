'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

export default function HomePage() {
  const router = useRouter();
  const [checked, setChecked] = useState(false);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (token) {
      router.replace('/dashboard');
    }
    setChecked(true);
  }, [router]);

  if (!checked) {
    return (
      <div className="flex flex-col items-center justify-center min-h-screen bg-background">
        <div className="animate-spin h-12 w-12 border-4 border-primary border-t-transparent rounded-full mb-4" />
        <p className="text-body-sm text-muted-foreground">Loading...</p>
      </div>
    );
  }

  // Not authenticated - show marketing page content inline
  return (
    <div className="min-h-screen bg-background">
      <nav className="sticky top-0 z-30 h-16 border-b border-border bg-background/80 backdrop-blur-sm">
        <div className="flex h-full items-center justify-between px-4 gap-4">
          <div className="flex items-center gap-2">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary">
              <svg className="h-5 w-5 text-primary-foreground" viewBox="0 0 32 32" fill="none">
                <rect width="32" height="32" rx="8" fill="#3B8354" />
                <path d="M8 12L12 16L20 8" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
            </div>
            <span className="font-semibold text-heading-sm text-foreground">DSir</span>
          </div>
          <div className="flex items-center gap-2 hidden sm:flex">
            <a href="/auth/signin" className="text-body-sm text-muted-foreground hover:text-primary transition-colors">
              Sign in
            </a>
            <a href="/auth/signup" className="text-body-sm font-medium text-primary-foreground hover:text-primary transition-colors">
              Get started
            </a>
          </div>
        </div>
      </nav>

      <section className="py-20 px-4 text-center">
        <div className="max-w-4xl mx-auto">
          <h1 className="text-display-xl font-bold text-foreground mb-6 tracking-tight">
            Learn. Practice. Master.
          </h1>
          <p className="text-body-lg text-muted-foreground mb-10 max-w-2xl mx-auto leading-relaxed">
            DSir is an AI-powered adaptive learning platform for CBSE Class XI Commerce
            students. Structured curriculum, progressive lessons, adaptive practice,
            intelligent revision, and personalised AI tutoring.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <a href="/auth/signup" className="flex-1 bg-primary text-primary-foreground px-8 py-4 rounded-xl text-body-lg font-semibold hover:bg-primary/90 transition-colors">
              Start learning for free
            </a>
            <a href="/auth/signin" className="flex-1 border border-border bg-background text-foreground px-8 py-4 rounded-xl text-body-lg font-semibold hover:bg-muted transition-colors">
              Sign in
            </a>
          </div>
        </div>
      </section>

      <section className="py-20 px-4 bg-muted/30">
        <div className="max-w-5xl mx-auto">
          <h2 className="text-heading-lg font-semibold text-foreground mb-12 text-center">
            How DSir works
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="p-8 rounded-xl bg-background border border-border">
              <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-6">
                <svg className="h-6 w-6 text-primary" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M12 2L2 7l10 5 10-5-10-5z" />
                  <path d="M2 17l10 5 10-5" />
                  <path d="M2 12l10 5 10-5" />
                </svg>
              </div>
              <h3 className="text-heading-sm font-semibold text-foreground mb-3">Structured Curriculum</h3>
              <p className="text-body-sm text-muted-foreground leading-relaxed">
                Official CBSE syllabus mapped from subjects to skills. Progress tracking at every level with prerequisite dependencies.
              </p>
            </div>
            <div className="p-8 rounded-xl bg-background border border-border">
              <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-6">
                <svg className="h-6 w-6 text-primary" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2z" />
                  <path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2z" />
                  <line x1="12" y1="3" x2="12" y2="21" />
                </svg>
              </div>
              <h3 className="text-heading-sm font-semibold text-foreground mb-3">Adaptive Practice</h3>
              <p className="text-body-sm text-muted-foreground leading-relaxed">
                18+ question types with difficulty-adaptive selection. Deterministic grading for numerical and accountancy, rubric-based evaluation for written answers.
              </p>
            </div>
            <div className="p-8 rounded-xl bg-background border border-border">
              <div className="h-12 w-12 rounded-lg bg-primary/10 flex items-center justify-center mb-6">
                <svg className="h-6 w-6 text-primary" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                </svg>
              </div>
              <h3 className="text-heading-sm font-semibold text-foreground mb-3">AI Tutor & Revision</h3>
              <p className="text-body-sm text-muted-foreground leading-relaxed">
                Contextual AI tutoring across multiple modes. FSRS-based spaced repetition scheduling and intelligent mistake tracking for targeted remediation.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="py-20 px-4">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-heading-lg font-semibold text-foreground mb-6">
            Ready to transform your learning?
          </h2>
          <p className="text-body-md text-muted-foreground mb-10">
            Join thousands of CBSE Commerce students mastering Accountancy, Business Studies, Economics, English, and Computer Science.
          </p>
          <a href="/auth/signup" className="inline-block bg-primary text-primary-foreground px-8 py-4 rounded-xl text-body-lg font-semibold hover:bg-primary/90 transition-colors">
            Create your account
          </a>
        </div>
      </section>

      <footer className="border-t border-border bg-background py-12 px-4">
        <div className="max-w-6xl mx-auto">
          <div className="flex flex-col md:flex-row justify-between items-center gap-6 mb-8">
            <div className="flex items-center gap-2">
              <div className="flex h-6 w-6 items-center justify-center rounded bg-primary">
                <svg className="h-4 w-4 text-primary-foreground" viewBox="0 0 32 32" fill="none">
                  <rect width="32" height="32" rx="8" fill="#3B8354" />
                  <path d="M8 12L12 16L20 8" stroke="white" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round" />
                </svg>
              </div>
              <span className="font-semibold text-heading-sm text-foreground">DSir</span>
            </div>
            <div className="flex gap-6 text-body-sm text-muted-foreground">
              <a href="/privacy" className="hover:text-primary transition-colors">Privacy Policy</a>
              <a href="/terms" className="hover:text-primary transition-colors">Terms of Service</a>
              <a href="/contact" className="hover:text-primary transition-colors">Contact</a>
              <a href="/help" className="hover:text-primary transition-colors">Help Center</a>
            </div>
          </div>
          <p className="text-body-xs text-muted-foreground text-center">
            DSir — AI-powered adaptive learning platform for CBSE Commerce students.
            &copy; {new Date().getFullYear()} DSir. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
