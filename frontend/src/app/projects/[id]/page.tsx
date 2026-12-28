"use client";

import { useState, useEffect } from "react";
import { useParams } from "next/navigation";
import { useQuery, useMutation } from "@tanstack/react-query";
import { projects } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { PageLoader, ErrorState } from "@/components/ui/States";
import { PageHeader } from "@/components/ui/PageHeader";
import { FolderKanban, Send, CheckCircle, Clock, Star } from "lucide-react";
import { cn, difficultyColor } from "@/lib/utils";
import toast from "react-hot-toast";
import type { ProjectDetail } from "@/lib/types";

export default function ProjectDetailPage() {
  const params = useParams<{ id: string }>();
  const [files, setFiles] = useState<Record<string, string>>({});
  const [activeFile, setActiveFile] = useState<string | null>(null);
  const [submitted, setSubmitted] = useState(false);

  const { data: project, isLoading, error, refetch } = useQuery({
    queryKey: ["project", params.id],
    queryFn: () => projects.get(params.id),
    enabled: !!params.id,
    retry: 1,
  });

  useEffect(() => {
    if (project?.starter_files) {
      setFiles(project.starter_files as Record<string, string>);
      setActiveFile(Object.keys(project.starter_files as object)[0] || null);
    }
  }, [project]);

  const submitMutation = useMutation({
    mutationFn: (code_files: Record<string, string>) => projects.submit(params.id, { code_files }),
    onSuccess: () => {
      setSubmitted(true);
      toast.success("Project submitted for review! 🎉");
    },
    onError: () => toast.error("Submission failed. Please try again."),
  });

  if (isLoading || !project) {
    if (error) return <ErrorState title="Couldn't load this project" description="Check your connection and try again." onRetry={() => refetch()} />;
    return <PageLoader label="Loading project..." />;
  }

  const fileNames = Object.keys(files);
  const p = project as ProjectDetail;

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <PageHeader
        backHref="/projects"
        backLabel="Projects"
        eyebrow="Project"
        title={p.title}
        actions={<Badge size="sm" className={difficultyColor(p.difficulty)}>{p.difficulty}</Badge>}
      >
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2 text-xs text-ink-tertiary">
          {p.is_capstone && (
            <span className="flex items-center gap-1 font-medium text-amber-700 dark:text-amber-400">
              <Star className="h-3.5 w-3.5 fill-current" aria-hidden="true" /> Capstone project
            </span>
          )}
          {p.estimated_duration_hours && (
            <span className="flex items-center gap-1 tabular-nums">
              <Clock className="h-3.5 w-3.5" aria-hidden="true" /> About {p.estimated_duration_hours}h
            </span>
          )}
          <span className="flex items-center gap-1 tabular-nums">
            <FolderKanban className="h-3.5 w-3.5" aria-hidden="true" /> {fileNames.length} starter {fileNames.length === 1 ? "file" : "files"}
          </span>
        </div>
      </PageHeader>

      <Card padding="md">
        <h2 className="font-display text-lg font-medium text-ink">Description</h2>
        <p className="mt-2 text-sm leading-relaxed text-ink-secondary">{p.description}</p>
        <h2 className="mb-2 mt-6 font-display text-lg font-medium text-ink">Requirements</h2>
        <pre className="whitespace-pre-wrap font-sans text-sm leading-relaxed text-ink-secondary">{p.requirements}</pre>
      </Card>

      {/* Code editor */}
      <Card padding="none" className="overflow-hidden">
        <div className="flex items-center border-b border-border dark:border-white/10 px-3">
          <span className="hidden sm:inline font-mono text-[10px] uppercase tracking-[0.14em] text-ink-tertiary pr-3 mr-1 border-r border-border dark:border-white/10">
            Files
          </span>
          <div className="flex items-center overflow-x-auto">
            {fileNames.map((name) => (
              <button
                key={name}
                onClick={() => setActiveFile(name)}
                className={cn(
                  "px-3 py-2.5 text-sm font-mono border-b-2 transition-colors whitespace-nowrap",
                  activeFile === name
                    ? "border-coral-500 text-ink"
                    : "border-transparent text-ink-tertiary hover:text-ink",
                )}
              >
                {name}
              </button>
            ))}
          </div>
        </div>
        {activeFile && (
          <textarea
            value={files[activeFile] || ""}
            onChange={(e) => setFiles((prev) => ({ ...prev, [activeFile!]: e.target.value }))}
            spellCheck={false}
            className="w-full h-[420px] bg-night-600 text-paper-50 dark:text-ink font-mono text-sm p-4 resize-none outline-none"
            style={{ fontFamily: "'JetBrains Mono', 'Fira Code', monospace", lineHeight: 1.7 }}
          />
        )}
      </Card>

      <div className="flex flex-wrap items-center justify-between gap-3">
        <p className="text-xs text-ink-tertiary">
          Your submission is reviewed and scored by a teacher.
        </p>
        {submitted ? (
          <div className="flex items-center gap-2 text-emerald-500 text-sm font-medium">
            <CheckCircle className="h-5 w-5" /> Submitted for review
          </div>
        ) : (
          <Button
            onClick={() => submitMutation.mutate(files)}
            loading={submitMutation.isPending}
            leftIcon={<Send className="h-4 w-4" />}
          >
            Submit Project
          </Button>
        )}
      </div>
    </div>
  );
}
