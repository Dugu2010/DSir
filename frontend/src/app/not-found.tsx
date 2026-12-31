import Link from "next/link";
import { Home, Search } from "lucide-react";

export default function NotFound() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center px-4">
      <div className="max-w-md text-center">
        <p className="font-display text-6xl font-medium text-coral-700 dark:text-coral-400">404</p>
        <h1 className="mt-3 font-display text-2xl font-medium text-ink">Page not found</h1>
        <p className="mt-2 text-ink-secondary">This page does not exist or has moved. Let&apos;s get you back to studying.</p>
        <div className="mt-7 flex flex-wrap items-center justify-center gap-3">
          <Link
            href="/"
            className="inline-flex h-10 items-center gap-2 rounded-full border border-border px-4 text-sm font-medium text-ink-secondary transition-colors hover:border-coral-300 hover:text-ink"
          >
            <Home className="h-4 w-4" aria-hidden="true" /> Home
          </Link>
          <Link
            href="/courses"
            className="inline-flex h-10 items-center gap-2 rounded-full bg-coral-500 px-4 text-sm font-medium text-on-coral transition-colors hover:bg-coral-600"
          >
            <Search className="h-4 w-4" aria-hidden="true" /> Browse Courses
          </Link>
        </div>
      </div>
    </div>
  );
}
