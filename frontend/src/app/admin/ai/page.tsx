"use client";

import { useState, useRef, useEffect } from "react";
import Link from "next/link";
import { useAuth } from "@/lib/auth";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { PageHeader } from "@/components/ui/PageHeader";
import {
  Upload, Sparkles, FileText, BookOpen, CheckCircle2,
  AlertCircle, Eye, Play, ChevronDown, ChevronRight,
  Loader2, Info,
} from "lucide-react";
import toast from "react-hot-toast";

const API = process.env.NEXT_PUBLIC_API_URL || "";

type Step = "upload" | "previewing" | "preview" | "importing" | "done" | "error";

export default function AdminAIPage() {
  const { user } = useAuth();
  const fileRef = useRef<HTMLInputElement>(null);

  const [file, setFile] = useState<File | null>(null);
  const [topic, setTopic] = useState("");
  const [step, setStep] = useState<Step>("upload");
  const [error, setError] = useState("");
  const [structure, setStructure] = useState<any>(null);
  const [sourceId, setSourceId] = useState("");
  const [summary, setSummary] = useState<any>(null);
  const [textPreview, setTextPreview] = useState("");
  const [textLen, setTextLen] = useState(0);
  const [mode, setMode] = useState<"local" | "ai" | "">("");
  const [modeReason, setModeReason] = useState("");
  const [importResult, setImportResult] = useState<any>(null);
  const [progress, setProgress] = useState<{ generated: number; total: number; done: boolean } | null>(null);
  const [expandedMods, setExpandedMods] = useState<Set<number>>(new Set());

  const token = typeof window !== "undefined" ? localStorage.getItem("access_token") : "";
  const headers = { Authorization: `Bearer ${token}` };

  // Which mode will run: "local" when no AI key is set, "ai" when one is.
  useEffect(() => {
    if (!token) return;
    let cancelled = false;
    fetch(`${API}/api/v1/admin/ai/config`, { headers: { Authorization: `Bearer ${token}` } })
      .then(r => (r.ok ? r.json() : null))
      .then(d => {
        if (cancelled || !d) return;
        setMode(d.mode === "ai" ? "ai" : "local");
        setModeReason(d.mode_reason || "");
      })
      .catch(() => { /* the preview response still reports the mode */ });
    return () => { cancelled = true; };
  }, [token]);

  // Poll generation progress until all lessons are ready.
  useEffect(() => {
    if (step !== "importing" || !importResult?.course_slug) return;
    let cancelled = false;
    const poll = async () => {
      try {
        const res = await fetch(`${API}/api/v1/admin/ai/import/${importResult.course_slug}/status`, {
          headers: { Authorization: `Bearer ${token}` },
        });
        if (!res.ok || cancelled) return;
        const s = await res.json();
        setProgress({ generated: s.generated, total: s.total, done: s.done });
        if (s.done) setStep("done");
      } catch {
        // transient network error — keep polling
      }
    };
    poll();
    const iv = setInterval(poll, 1500);
    return () => { cancelled = true; clearInterval(iv); };
  }, [step, importResult?.course_slug, token]);

  const isAdmin = user?.role === "superadmin" || user?.role === "admin";
  if (!isAdmin) {
    return (
      <div className="max-w-xl mx-auto mt-20 text-center">
        <div className="h-16 w-16 rounded-lg bg-red-500/10 flex items-center justify-center mx-auto mb-4">
          <AlertCircle className="h-8 w-8 text-red-500" />
        </div>
        <h2 className="font-display text-xl font-medium text-ink">Admin Access Only</h2>
        <p className="text-ink-secondary mt-2">This page requires admin privileges.</p>
      </div>
    );
  }

  const isLocal = mode === "local";

  const uploadAndPreview = async () => {
    if (!file) return;
    setStep("previewing");
    setError("");
    try {
      const fd = new FormData();
      fd.append("file", file);
      const qs = topic ? `?topic=${encodeURIComponent(topic)}` : "";
      const res = await fetch(`${API}/api/v1/admin/ai/preview${qs}`, {
        method: "POST", headers: { Authorization: `Bearer ${token}` }, body: fd,
      });
      if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.message || e.detail || "Preview failed");
      }
      const data = await res.json();
      setStructure(data.structure);
      setSourceId(data.source_id || "");
      setSummary(data.summary);
      setTextPreview(data.text_preview || "");
      setTextLen(data.text_length || 0);
      setMode(data.mode === "ai" ? "ai" : "local");
      setModeReason(data.mode_reason || "");
      // Show every detected module and its lessons straight away.
      setExpandedMods(new Set((data.structure?.modules || []).map((_: any, i: number) => i)));
      setStep("preview");
      toast.success(`Extracted ${data.summary?.modules || 0} modules, ${data.summary?.lessons || 0} lessons`);
    } catch (e: any) {
      setError(e.message);
      setStep("error");
      toast.error(e.message);
    }
  };

  const importCourse = async () => {
    if (!structure) return;
    setStep("importing");
    setError("");
    setImportResult(null);
    setProgress(null);
    try {
      const res = await fetch(`${API}/api/v1/admin/ai/import`, {
        method: "POST",
        headers: { ...headers, "Content-Type": "application/json" },
        body: JSON.stringify({ ...structure, source_id: sourceId }),
      });
      if (!res.ok) {
        const e = await res.json().catch(() => ({}));
        throw new Error(e.message || e.detail || "Import failed");
      }
      const data = await res.json();
      setImportResult(data);
      if (data.mode) setMode(data.mode === "ai" ? "ai" : "local");
      setProgress({ generated: 0, total: data.lesson_count || 0, done: data.lesson_count === 0 });
      setStep("importing");
      if (data.mode === "ai") {
        toast.success(`Course created — generating ${data.lesson_count} lessons in the background...`);
      } else {
        toast.success("Course created — lessons are filled from your document.");
      }
    } catch (e: any) {
      setError(e.message);
      setStep("error");
      toast.error(e.message);
    }
  };

  const reset = () => {
    setFile(null); setTopic(""); setStep("upload"); setError("");
    setStructure(null); setSourceId(""); setSummary(null); setImportResult(null);
    setTextPreview(""); setTextLen(0); setProgress(null);
  };

  const toggleModule = (idx: number) => {
    const next = new Set(expandedMods);
    next.has(idx) ? next.delete(idx) : next.add(idx);
    setExpandedMods(next);
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const f = e.dataTransfer.files?.[0];
    if (f) { setFile(f); setStep("upload"); setError(""); }
  };

  // ── UPLOAD ──
  if (step === "upload" || step === "previewing") {
    return (
      <div className="max-w-3xl mx-auto space-y-6">
        <PageHeader
          backHref="/admin"
          backLabel="Admin"
          eyebrow="Admin tools"
          title="AI Course Generator"
          description="Upload a handbook, textbook or your notes. AI reads it and drafts a course you can check before it goes live."
        />

        {/* Mode notice: calm, shown when no AI key is set. */}
        {isLocal && (
          <div data-testid="local-mode-notice">
          <Card padding="md">
            <div className="flex items-start gap-3">
              <span className="h-9 w-9 rounded-lg border border-border bg-surface-tertiary flex items-center justify-center flex-shrink-0">
                <Info className="h-4 w-4 text-ink-secondary" />
              </span>
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <p className="font-display font-medium text-ink">Local mode</p>
                  <Badge size="sm" variant="outline">No AI key set</Badge>
                </div>
                <p className="text-sm text-ink-secondary mt-1 leading-relaxed">
                  No AI key is set, so the course outline is built locally from the document headings and the lesson text
                  is copied from your file. No exercises are generated. You can review the outline before you import it.
                </p>
              </div>
            </div>
          </Card>
          </div>
        )}
        {mode === "ai" && (
          <div data-testid="ai-mode-notice">
          <Card padding="md">
            <div className="flex items-start gap-3">
              <span className="h-9 w-9 rounded-lg border border-border bg-surface-tertiary flex items-center justify-center flex-shrink-0">
                <Sparkles className="h-4 w-4 text-ink-secondary" />
              </span>
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <p className="font-display font-medium text-ink">AI mode</p>
                  <Badge size="sm" variant="outline">AI key set</Badge>
                </div>
                <p className="text-sm text-ink-secondary mt-1 leading-relaxed">
                  An AI key is set. AI will draft the outline, write the lesson text and generate exercises and quizzes
                  from your document.
                </p>
              </div>
            </div>
          </Card>
          </div>
        )}

        <Card padding="lg">
          <div
            onDragOver={e => e.preventDefault()}
            onDrop={handleDrop}
            onClick={() => fileRef.current?.click()}
            className="border-2 border-dashed border-border dark:border-white/15 rounded-xl p-10 text-center cursor-pointer hover:border-coral-400 dark:hover:border-coral-500/40 transition-colors"
          >
            <input ref={fileRef} data-testid="ai-file-input" type="file" accept=".pdf,.docx,.png,.jpg,.jpeg,.webp,.txt,.md,.py" onChange={e => { const f = e.target.files?.[0]; if (f) { setFile(f); setStep("upload"); setError(""); } }} className="hidden" />
            {file ? (
              <div className="space-y-2">
                <div className="h-14 w-14 rounded-lg bg-coral-500/10 flex items-center justify-center mx-auto">
                  <FileText className="h-7 w-7 text-coral-700 dark:text-coral-400" />
                </div>
                <p className="font-display font-medium text-ink text-lg break-all">{file.name}</p>
                <p className="text-sm text-ink-tertiary">{(file.size / 1024).toFixed(0)} KB · click or drop another file to change it</p>
              </div>
            ) : (
              <div className="space-y-3">
                <div className="h-14 w-14 rounded-lg border border-border dark:border-white/10 bg-surface-tertiary dark:bg-white/5 flex items-center justify-center mx-auto">
                  <Upload className="h-7 w-7 text-ink-tertiary" />
                </div>
                <p className="font-display font-medium text-ink">Drop your file here</p>
                <p className="text-sm text-ink-tertiary">PDF · DOCX · TXT · MD · Image (max 10 MB)</p>
              </div>
            )}
          </div>

          {file && (
            <div className="mt-4 space-y-3">
              <input
                type="text" value={topic}
                onChange={e => setTopic(e.target.value)}
                placeholder="What's this about? (optional, e.g. Python Programming)"
                className="w-full h-10 px-4 rounded-lg border border-border dark:border-white/10 bg-surface text-sm text-ink placeholder:text-ink-tertiary focus:outline-none focus:ring-2 focus:ring-coral-500"
              />
              <Button
                onClick={uploadAndPreview}
                disabled={step === "previewing"}
                size="lg" className="w-full"
                leftIcon={step === "previewing" ? <Loader2 className="h-5 w-5 animate-spin" /> : <Sparkles className="h-5 w-5" />}
              >
                {step === "previewing"
                  ? (isLocal ? "Reading the document..." : "AI is analyzing...")
                  : (isLocal ? "Build outline from document" : "Analyze with AI")}
              </Button>
              {isLocal && (
                <p className="text-xs text-ink-tertiary text-center">
                  Nothing is sent to an AI service. The outline comes from the headings in your file.
                </p>
              )}
            </div>
          )}
        </Card>
      </div>
    );
  }

  // ── ERROR ──
  if (step === "error") {
    return (
      <div className="max-w-2xl mx-auto">
        <Card padding="lg" className="text-center space-y-4">
          <div className="h-14 w-14 rounded-lg bg-red-500/10 flex items-center justify-center mx-auto">
            <AlertCircle className="h-7 w-7 text-red-500" />
          </div>
          <p className="font-medium text-red-600 dark:text-red-400">{error}</p>
          <Button variant="outline" onClick={reset}>Try Again</Button>
        </Card>
      </div>
    );
  }

  // ── PREVIEW ──
  if (step === "preview") {
    const mods = structure?.modules || [];
    const course = structure?.course || {};
    const lessonTotal = mods.reduce((n: number, m: any) => n + (m.lessons?.length || 0), 0);

    return (
      <div className="max-w-4xl mx-auto space-y-6">
        <PageHeader
          backHref="/admin"
          backLabel="Admin"
          eyebrow="Course preview"
          title="Review the course before import"
          description="Check the outline and lessons. Nothing is added until you approve it."
          actions={
            <div className="flex flex-wrap gap-2">
              <Button variant="ghost" onClick={reset}>Cancel</Button>
              <Button onClick={importCourse} leftIcon={<CheckCircle2 className="h-4 w-4" />}>
                Approve & Import
              </Button>
            </div>
          }
        />

        {/* Course header */}
        <Card padding="lg">
          <div className="flex flex-wrap items-center justify-between gap-2 mb-2">
            <p className="text-xs font-semibold uppercase tracking-[0.12em] text-ink-tertiary">
              Extracted course
            </p>
            <span data-testid="preview-mode-badge">
              <Badge size="sm" variant="outline">
                {isLocal ? "Local mode · no AI key" : "AI mode"}
              </Badge>
            </span>
          </div>
          <h2 className="font-display text-xl font-medium text-ink break-words">{course.title}</h2>
          <div className="flex flex-wrap gap-2 mt-3">
            <Badge variant="outline">{course.difficulty}</Badge>
            <Badge variant="outline">{summary?.modules} modules</Badge>
            <Badge variant="outline">{summary?.lessons} lessons</Badge>
          </div>
          <p className="text-sm text-ink-secondary mt-3">{course.description}</p>
          {course.skill_tags?.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2">
              {course.skill_tags.map((t: string) => <Badge key={t} size="sm">{t}</Badge>)}
            </div>
          )}
          <p className="text-xs text-ink-tertiary mt-4" data-testid="preview-text-length">
            Read {textLen.toLocaleString()} characters of text from {file ? file.name : "the document"} and found {mods.length} modules with {lessonTotal} lessons.
            {isLocal
              ? " Each lesson is filled from the matching part of the document. No exercises are generated."
              : " Lesson text and exercises will be written by AI after import."}
          </p>
        </Card>

        {/* Module/lesson tree */}
        <div className="space-y-2">
          {mods.map((mod: any, mi: number) => (
            <Card key={mi} padding="none" className="overflow-hidden">
              <button
                onClick={() => toggleModule(mi)}
                className="w-full flex items-center gap-3 px-5 py-4 text-left hover:bg-surface-tertiary/50 dark:hover:bg-white/[0.03] transition-colors"
              >
                <span className="h-7 w-7 rounded-lg bg-coral-500/10 flex items-center justify-center font-mono text-xs font-medium text-coral-700 dark:text-coral-400 flex-shrink-0">
                  {String(mi + 1).padStart(2, "0")}
                </span>
                <span className="font-display font-medium text-ink text-sm flex-1 min-w-0 break-words">{mod.title}</span>
                <Badge size="sm" variant="outline">{mod.lessons?.length || 0} lessons</Badge>
                {expandedMods.has(mi) ? <ChevronDown className="h-4 w-4 text-ink-tertiary flex-shrink-0" /> : <ChevronRight className="h-4 w-4 text-ink-tertiary flex-shrink-0" />}
              </button>
              {expandedMods.has(mi) && (
                <div className="border-t border-border dark:border-white/10 px-5 py-2 space-y-1 bg-surface-tertiary/40 dark:bg-white/[0.02]">
                  {mod.lessons?.map((l: any, li: number) => (
                    <div key={li} className="flex items-center gap-3 px-2 py-2 rounded-lg text-sm">
                      <Play className="h-3 w-3 text-ink-tertiary flex-shrink-0" />
                      <span className="text-ink-secondary flex-1 min-w-0 break-words">{l.title}</span>
                      <span className="text-xs text-ink-tertiary flex-shrink-0">
                        {isLocal && l.content_markdown ? `${l.content_markdown.split(/\s+/).length} words` : l.difficulty}
                      </span>
                    </div>
                  ))}
                </div>
              )}
            </Card>
          ))}
        </div>

        {/* Text preview */}
        {textPreview && (
          <details className="group">
            <summary className="flex items-center gap-2 px-4 py-2 text-xs text-ink-tertiary cursor-pointer hover:text-ink-secondary">
              <Eye className="h-3 w-3" /> Extracted text ({textLen.toLocaleString()} chars)
            </summary>
            <Card padding="md" className="mt-2">
              <pre className="text-xs text-ink-secondary whitespace-pre-wrap font-mono max-h-48 overflow-y-auto">{textPreview}</pre>
            </Card>
          </details>
        )}
      </div>
    );
  }

  // ── IMPORTING ──
  if (step === "importing") {
    const pct = progress && progress.total > 0 ? Math.round((progress.generated / progress.total) * 100) : 0;
    const localImport = importResult?.mode === "local" || isLocal;
    return (
      <div className="max-w-xl mx-auto">
        <Card padding="lg" className="text-center space-y-6">
          <div className="h-16 w-16 rounded-xl border border-coral-500/25 bg-coral-500/10 flex items-center justify-center mx-auto">
            <Loader2 className="h-8 w-8 text-coral-700 dark:text-coral-400 animate-spin" />
          </div>
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-ink-tertiary mb-2">
              {localImport ? "Local mode" : "Pipeline running"}
            </p>
            <p className="font-display font-medium text-ink text-lg">
              {localImport ? "Building the course from your document..." : "Generating course content..."}
            </p>
            <p className="text-ink-secondary text-sm mt-1">
              {progress ? `${progress.generated} of ${progress.total} lessons ready` : "Starting..."}
            </p>
          </div>
          <div className="h-1.5 rounded-full bg-surface-tertiary dark:bg-white/10 overflow-hidden">
            <div
              className="h-full rounded-full bg-coral-500 transition-all duration-500"
              style={{ width: `${pct}%` }}
            />
          </div>
          <p className="text-xs text-ink-tertiary">
            {localImport
              ? "Lesson text comes straight from your document. No exercises are generated in local mode."
              : "This runs in the background — you can leave this page and come back later."}
          </p>
          <div className="flex justify-center gap-2">
            <Link href={`/courses/${importResult?.course_slug}`}>
              <Button variant="outline" size="sm">View course now</Button>
            </Link>
            <Button variant="ghost" size="sm" onClick={reset}>Create another</Button>
          </div>
        </Card>
      </div>
    );
  }

  // ── DONE ──
  if (step === "done" && importResult) {
    const localImport = importResult?.mode === "local" || isLocal;
    return (
      <div className="max-w-xl mx-auto">
        <Card padding="lg" className="text-center space-y-6">
          <div className="h-16 w-16 rounded-xl border border-emerald-500/25 bg-emerald-500/10 flex items-center justify-center mx-auto">
            <CheckCircle2 className="h-8 w-8 text-emerald-600 dark:text-emerald-400" />
          </div>
          <div>
            <p className="font-mono text-[10px] uppercase tracking-[0.22em] text-ink-tertiary mb-2">
              {localImport ? "Import complete" : "Pipeline complete"}
            </p>
            <h2 className="font-display text-xl font-medium text-ink">Course imported</h2>
            <p className="text-ink-secondary text-sm mt-1">
              {localImport
                ? "Every lesson is filled from your document. No exercises or quizzes were generated in local mode."
                : "All lesson content and exercises generated."}
            </p>
            <div className="flex flex-wrap justify-center gap-3 mt-3">
              <Badge variant="outline">{importResult.module_count} modules</Badge>
              <Badge variant="outline">{importResult.lesson_count} lessons</Badge>
              <Badge variant="outline">{localImport ? "Local mode" : "AI mode"}</Badge>
            </div>
          </div>
          <div className="flex flex-wrap justify-center gap-3">
            <Link href={`/courses/${importResult.course_slug}`}>
              <Button leftIcon={<BookOpen className="h-4 w-4" />}>View course</Button>
            </Link>
            <Button variant="outline" onClick={reset}>Create another</Button>
          </div>
        </Card>
      </div>
    );
  }

  return null;
}
