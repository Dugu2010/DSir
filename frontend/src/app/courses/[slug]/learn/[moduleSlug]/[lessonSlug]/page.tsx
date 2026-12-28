"use client";

import { useEffect } from "react";
import { useParams, useRouter } from "next/navigation";
import { PageLoader } from "@/components/ui/States";

/**
 * Deep links to a single lesson keep working: they hand over to the course
 * player with that lesson selected, so there is only one lesson experience.
 */
export default function LessonDeepLinkPage() {
  const router = useRouter();
  const params = useParams<{ slug: string; moduleSlug: string; lessonSlug: string }>();

  useEffect(() => {
    if (!params.slug || !params.lessonSlug) return;
    router.replace(
      `/courses/${params.slug}/learn?lesson=${encodeURIComponent(params.lessonSlug)}`
    );
  }, [params.slug, params.lessonSlug, router]);

  return (
    <div className="flex h-[100dvh] items-center justify-center bg-surface-secondary dark:bg-night-600">
      <PageLoader label="Opening lesson" />
    </div>
  );
}
