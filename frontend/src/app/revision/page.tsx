"use client";

import { useEffect, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { revision as revisionApi } from "@/lib/api";
import { Card } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Input } from "@/components/ui/Input";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader, ErrorState, EmptyState } from "@/components/ui/States";
import { Layers, Plus, RotateCw } from "lucide-react";
import { Tabs } from "@/components/ui/Tabs";
import { RevisionSheets } from "@/components/revision/RevisionSheets";
import type { Flashcard } from "@/lib/types";
import toast from "react-hot-toast";

const RATINGS = [
  { quality: 1, label: "Again", hint: "Forgot it", className: "border-red-500/30 bg-red-500/[0.07] text-red-700 hover:bg-red-500/15 dark:text-red-300" },
  { quality: 2, label: "Hard", hint: "Almost", className: "border-amber-500/30 bg-amber-500/[0.07] text-amber-800 hover:bg-amber-500/15 dark:text-amber-300" },
  { quality: 3, label: "Good", hint: "Got it", className: "border-emerald-500/30 bg-emerald-500/[0.07] text-emerald-700 hover:bg-emerald-500/10 dark:text-emerald-300 dark:hover:bg-emerald-500/15" },
  { quality: 4, label: "Easy", hint: "Knew it", className: "border-coral-500/30 bg-coral-500/[0.07] text-coral-700 hover:bg-coral-500/15 dark:text-coral-400" },
];

export default function RevisionPage() {
  const queryClient = useQueryClient();
  const [showCreate, setShowCreate] = useState(false);
  const [front, setFront] = useState("");
  const [back, setBack] = useState("");
  const [currentCard, setCurrentCard] = useState(0);
  const [flipped, setFlipped] = useState(false);
  const [tab, setTab] = useState<"cards" | "sheets">("cards");

  const { data: dueCards, isLoading: cardsLoading, error: cardsError, refetch: refetchCards } = useQuery<Flashcard[]>({
    queryKey: ["due-flashcards"],
    queryFn: () => revisionApi.getDueFlashcards(),
  });

  const { data: stats } = useQuery<{
    total_cards: number;
    due_today: number;
    reviewed_this_week: number;
    average_ease_factor: number;
  }>({
    queryKey: ["revision-stats"],
    queryFn: () => revisionApi.getStats(),
  });

  const reviewMutation = useMutation({
    mutationFn: ({ cardId, quality }: { cardId: string; quality: number }) =>
      revisionApi.reviewFlashcard(cardId, quality),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["due-flashcards"] });
      queryClient.invalidateQueries({ queryKey: ["revision-stats"] });
      queryClient.invalidateQueries({ queryKey: ["dashboard"] });
      setFlipped(false);
    },
    onError: () => toast.error("Could not save your rating. Please try again."),
  });

  const createMutation = useMutation({
    mutationFn: () => revisionApi.createFlashcard({ front_content: front, back_content: back }),
    onSuccess: () => {
      toast.success("Flashcard added");
      setFront("");
      setBack("");
      setShowCreate(false);
      queryClient.invalidateQueries({ queryKey: ["due-flashcards"] });
      queryClient.invalidateQueries({ queryKey: ["revision-stats"] });
    },
    onError: () => toast.error("Could not create the flashcard."),
  });

  // Keep the cursor inside the queue when cards leave it after a review.
  useEffect(() => {
    if (dueCards && currentCard >= dueCards.length) {
      setCurrentCard(Math.max(0, dueCards.length - 1));
      setFlipped(false);
    }
  }, [dueCards, currentCard]);

  const card = dueCards && dueCards.length > 0 ? dueCards[Math.min(currentCard, dueCards.length - 1)] : null;

  const handleReview = (quality: number) => {
    if (!card || reviewMutation.isPending) return;
    reviewMutation.mutate({ cardId: card.id, quality });
    if (dueCards && currentCard + 1 < dueCards.length) setCurrentCard(currentCard + 1);
    else setCurrentCard(0);
  };

  // Keyboard: Space flips, 1–4 rates. Ignored while typing in the new-card form.
  useEffect(() => {
    const onKey = (event: KeyboardEvent) => {
      const target = event.target as HTMLElement | null;
      if (target && ["INPUT", "TEXTAREA", "SELECT"].includes(target.tagName)) return;
      if (!card) return;
      if (event.code === "Space") {
        event.preventDefault();
        setFlipped((value) => !value);
      } else if (flipped && ["1", "2", "3", "4"].includes(event.key)) {
        handleReview(Number(event.key));
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  return (
    <div className="mx-auto max-w-3xl space-y-8">
      <PageHeader
        title="Revision"
        description={
          tab === "cards"
            ? "Short reviews at the right time. Flip each card, say the answer to yourself, then rate how it felt."
            : "One-page revision sheets for every chapter: key terms, formulas and formats. Read one before a test."
        }
        className="print-hide"
        actions={
          tab === "cards" ? (
            <Button
              variant={showCreate ? "outline" : "primary"}
              leftIcon={<Plus className="h-4 w-4" />}
              onClick={() => setShowCreate((v) => !v)}
              aria-expanded={showCreate}
            >
              New Flashcard
            </Button>
          ) : undefined
        }
      >
        <Tabs
          className="mt-5 print-hide"
          activeTab={tab}
          onChange={(id) => setTab(id as "cards" | "sheets")}
          tabs={[
            { id: "cards", label: "Flashcards" },
            { id: "sheets", label: "Revision sheets" },
          ]}
        />
      </PageHeader>

      {tab === "sheets" ? (
        <RevisionSheets onOpenFlashcards={() => setTab("cards")} />
      ) : (
        <>

      {/* Compact stats */}
      {stats && (
        <div className="grid grid-cols-3 gap-3">
          {[
            { label: "Due today", value: stats.due_today, accent: true },
            { label: "All cards", value: stats.total_cards },
            { label: "Reviewed this week", value: stats.reviewed_this_week },
          ].map((item) => (
            <div key={item.label} className="rounded-2xl border border-border bg-surface px-4 py-3.5">
              <p className="text-[11px] font-medium uppercase tracking-[0.12em] text-ink-tertiary">{item.label}</p>
              <p className={`mt-1 font-display text-2xl font-medium leading-none tabular-nums ${item.accent && item.value > 0 ? "text-coral-700 dark:text-coral-400" : "text-ink"}`}>
                {item.value}
              </p>
            </div>
          ))}
        </div>
      )}

      {/* Create a card */}
      {showCreate && (
        <Card padding="md">
          <h2 className="font-display text-lg font-medium text-ink">New flashcard</h2>
          <p className="mt-0.5 text-sm text-ink-secondary">Write one idea per card. Keep the answer short.</p>
          <div className="mt-4 space-y-3">
            <Input label="Front" placeholder="Question or concept..." value={front} onChange={(e) => setFront(e.target.value)} />
            <Input label="Back" placeholder="Answer or explanation..." value={back} onChange={(e) => setBack(e.target.value)} />
            <div className="flex justify-end gap-2">
              <Button variant="ghost" size="sm" onClick={() => setShowCreate(false)}>Cancel</Button>
              <Button
                size="sm"
                onClick={() => createMutation.mutate()}
                loading={createMutation.isPending}
                disabled={!front.trim() || !back.trim()}
              >
                Create Card
              </Button>
            </div>
          </div>
        </Card>
      )}

      {/* Review area */}
      {cardsLoading ? (
        <PageLoader label="Finding cards due today" />
      ) : cardsError ? (
        <ErrorState
          title="Couldn't load flashcards"
          description="Check your connection and try again."
          onRetry={() => refetchCards()}
        />
      ) : card ? (
        <div className="space-y-5">
          <div>
            <div className="mb-2 flex items-center justify-between text-xs text-ink-tertiary">
              <span>Card {Math.min(currentCard, (dueCards?.length ?? 1) - 1) + 1} of {dueCards?.length}</span>
              <span className="flex items-center gap-1.5">
                <RotateCw className="h-3 w-3" aria-hidden="true" /> Press Space to flip
              </span>
            </div>
            <div className="h-1.5 overflow-hidden rounded-full bg-surface-tertiary dark:bg-white/10" aria-hidden="true">
              <div
                className="h-full rounded-full bg-coral-500 transition-all duration-500"
                style={{ width: `${Math.round((Math.min(currentCard, (dueCards?.length ?? 1) - 1) / (dueCards?.length ?? 1)) * 100)}%` }}
              />
            </div>
          </div>

          {/* Flip card */}
          <button
            type="button"
            onClick={() => setFlipped((v) => !v)}
            aria-pressed={flipped}
            aria-label={flipped ? "Show question" : "Show answer"}
            className="group block h-[320px] w-full cursor-pointer text-left sm:h-[340px] [perspective:1400px]"
          >
            <div
              className="relative h-full w-full transition-transform duration-500 [transform-style:preserve-3d]"
              style={{ transform: flipped ? "rotateY(180deg)" : "rotateY(0deg)" }}
            >
              {/* Front */}
              <div
                className="absolute inset-0 flex flex-col items-center justify-center rounded-2xl border border-border bg-surface p-8 text-center shadow-sm transition-colors group-hover:border-coral-300 group-hover:bg-surface-secondary/40 [backface-visibility:hidden] dark:group-hover:border-border dark:group-hover:bg-surface"
                style={{ backfaceVisibility: "hidden" }}
              >
                <span className="mb-3 rounded-full bg-coral-500/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-coral-700 dark:text-coral-400">
                  Question
                </span>
                <p className="max-h-[180px] overflow-y-auto font-display text-xl font-medium leading-relaxed text-ink sm:text-2xl">
                  {card.front_content}
                </p>
                <p className="mt-5 text-xs text-ink-tertiary">Tap the card to see the answer</p>
              </div>
              {/* Back */}
              <div
                className="absolute inset-0 flex flex-col items-center justify-center rounded-2xl border border-coral-300 bg-surface p-8 text-center shadow-sm transition-colors group-hover:border-coral-500/60 dark:border-coral-500/40 dark:group-hover:border-coral-500/40"
                style={{ backfaceVisibility: "hidden", transform: "rotateY(180deg)" }}
              >
                <span className="mb-3 rounded-full bg-emerald-500/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-emerald-700 dark:text-emerald-400">
                  Answer
                </span>
                <p className="max-h-[190px] overflow-y-auto whitespace-pre-wrap text-[17px] leading-relaxed text-ink">
                  {card.back_content}
                </p>
                <p className="mt-5 text-xs text-ink-tertiary">Rate how well you recalled it</p>
              </div>
            </div>
          </button>

          {/* Rating row */}
          {flipped ? (
            <div className="animate-fade-in">
              <p className="mb-2 text-center text-xs font-medium uppercase tracking-[0.12em] text-ink-tertiary">
                How did it go?
              </p>
              <div className="grid grid-cols-2 gap-2.5 sm:grid-cols-4">
                {RATINGS.map(({ quality, label, hint, className }, index) => (
                  <button
                    key={quality}
                    type="button"
                    onClick={() => handleReview(quality)}
                    disabled={reviewMutation.isPending}
                    className={`flex flex-col items-center gap-0.5 rounded-2xl border px-4 py-3 font-medium transition-colors disabled:opacity-60 ${className}`}
                  >
                    <span className="text-sm">{label}</span>
                    <span className="text-[11px] font-normal opacity-80">
                      {hint} · {index + 1}
                    </span>
                  </button>
                ))}
              </div>
            </div>
          ) : (
            <p className="text-center text-sm text-ink-tertiary">
              Recall the answer first, then flip the card.
            </p>
          )}
        </div>
      ) : (
        <EmptyState
          icon={<Layers className="h-5 w-5" />}
          title="You're all caught up"
          description="No cards are due right now. Make a new flashcard for something you want to remember, or come back later."
          action={
            <Button leftIcon={<Plus className="h-4 w-4" />} onClick={() => setShowCreate(true)}>
              Add a card
            </Button>
          }
        />
      )}
        </>
      )}
    </div>
  );
}
