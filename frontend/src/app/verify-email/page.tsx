"use client";

import { Suspense, useEffect, useState } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { auth } from "@/lib/api";
import { GraduationCap, CheckCircle2, XCircle, Loader2 } from "lucide-react";

function VerifyEmailContent() {
  const searchParams = useSearchParams();
  const token = searchParams.get("token") || "";
  const [status, setStatus] = useState<"loading" | "success" | "error">("loading");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!token) {
      setStatus("error");
      setMessage("The verification link is missing its token.");
      return;
    }
    auth
      .verifyEmail(token)
      .then(() => setStatus("success"))
      .catch((e: any) => {
        setStatus("error");
        setMessage(e?.detail || "Verification failed. The link may have expired.");
      });
  }, [token]);

  return (
    <main className="flex min-h-screen items-center justify-center bg-surface-secondary px-4 py-12 transition-colors dark:bg-night-600">
      <div className="w-full max-w-md text-center">
        <Link href="/" className="mb-8 inline-flex items-center gap-2.5">
          <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-ink dark:border-white/10 dark:bg-paper-50">
            <GraduationCap className="h-4 w-4 text-coral-500" aria-hidden="true" />
          </div>
          <span className="font-display text-xl font-semibold text-ink">DSir</span>
        </Link>

        <div className="rounded-2xl border border-border bg-surface p-8">
          {status === "loading" && (
            <>
              <Loader2 className="mx-auto h-8 w-8 animate-spin text-coral-500" aria-hidden="true" />
              <p className="mt-4 text-sm text-ink-secondary">Checking your email...</p>
            </>
          )}
          {status === "success" && (
            <>
              <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-emerald-500/10">
                <CheckCircle2 className="h-7 w-7 text-emerald-600 dark:text-emerald-400" aria-hidden="true" />
              </div>
              <h1 className="font-display text-2xl font-medium text-ink">Email verified</h1>
              <p className="mt-2 text-sm text-ink-secondary">Your account is now fully active.</p>
              <Link
                href="/dashboard"
                className="mt-6 inline-flex h-11 w-full items-center justify-center rounded-full bg-coral-500 px-5 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
              >
                Go to Today
              </Link>
            </>
          )}
          {status === "error" && (
            <>
              <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-red-500/10">
                <XCircle className="h-7 w-7 text-red-600 dark:text-red-400" aria-hidden="true" />
              </div>
              <h1 className="font-display text-2xl font-medium text-ink">Verification failed</h1>
              <p className="mt-2 text-sm text-ink-secondary">{message}</p>
              <Link
                href="/login"
                className="mt-6 inline-flex h-11 w-full items-center justify-center rounded-full border border-border px-5 text-sm font-medium text-ink-secondary transition-colors hover:border-coral-300 hover:text-ink"
              >
                Back to sign in
              </Link>
            </>
          )}
        </div>
      </div>
    </main>
  );
}

export default function VerifyEmailPage() {
  return (
    <Suspense
      fallback={
        <div className="flex min-h-screen items-center justify-center bg-surface-secondary dark:bg-night-600">
          <Loader2 className="h-8 w-8 animate-spin text-coral-500" aria-label="Loading" />
        </div>
      }
    >
      <VerifyEmailContent />
    </Suspense>
  );
}
