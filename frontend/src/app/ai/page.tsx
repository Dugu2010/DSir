"use client";

import { Suspense, useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { ai as aiApi } from "@/lib/api";
import { Button } from "@/components/ui/Button";
import { PageHeader } from "@/components/ui/PageHeader";
import { PageLoader } from "@/components/ui/States";
import {
  Sparkles, Send, Plus, MessageSquare, Trash2, GraduationCap, Code2, Bug,
  Briefcase, MessageCircle, PanelLeft, X, Lightbulb, ListChecks, CalendarCheck, BookOpen,
} from "lucide-react";
import toast from "react-hot-toast";

const assistants = [
  { type: "tutor", label: "Tutor", desc: "Learn a concept step by step", icon: GraduationCap },
  { type: "mentor", label: "Study coach", desc: "Plan and stay on track", icon: Sparkles },
  { type: "reviewer", label: "Code reviewer", desc: "Get your code reviewed", icon: Code2 },
  { type: "debugger", label: "Debugger", desc: "Find and fix a bug", icon: Bug },
  { type: "career", label: "Career guide", desc: "Ask about future paths", icon: Briefcase },
];

function assistantLabel(type: string) {
  return assistants.find((a) => a.type === type)?.label || "Tutor";
}

function AssistantText({ content }: { content: string }) {
  const linkClass =
    "font-medium text-coral-700 underline decoration-coral-500/40 underline-offset-2 hover:decoration-coral-500 dark:text-coral-400";
  return (
    <div className="whitespace-pre-wrap break-words text-[15px] leading-relaxed text-ink">
      {content.split(/(\*\*[^*]+\*\*|\[[^\]]+\]\([^)]+\))/g).map((part, i) => {
        const link = /^\[([^\]]+)\]\(([^)]+)\)$/.exec(part);
        if (link) {
          const [, label, href] = link;
          return href.startsWith("/") ? (
            <Link key={i} href={href} className={linkClass}>
              {label}
            </Link>
          ) : (
            <a key={i} href={href} target="_blank" rel="noopener noreferrer" className={linkClass}>
              {label}
            </a>
          );
        }
        if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
          return (
            <strong key={i} className="font-semibold">{part.slice(2, -2)}</strong>
          );
        }
        return <span key={i}>{part}</span>;
      })}
    </div>
  );
}

function AIChat() {
  const queryClient = useQueryClient();
  const router = useRouter();
  const searchParams = useSearchParams();
  const messagesListRef = useRef<HTMLDivElement>(null);
  const autoSentRef = useRef(false);

  const [activeConv, setActiveConv] = useState<string | null>(null);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [starting, setStarting] = useState(false);
  const [chatsOpen, setChatsOpen] = useState(false);

  const { data: conversations, isLoading: convLoading } = useQuery({
    queryKey: ["ai-conversations"],
    queryFn: () => aiApi.getConversations(),
  });

  const { data: aiMode } = useQuery({
    queryKey: ["ai-mode"],
    queryFn: () => aiApi.getMode(),
    staleTime: 5 * 60 * 1000,
    retry: false,
  });
  const localMode = aiMode?.mode === "local";

  const { data: messages, isLoading: messagesLoading } = useQuery({
    queryKey: ["ai-messages", activeConv],
    queryFn: () => aiApi.getMessages(activeConv!),
    enabled: !!activeConv,
  });

  const activeConversation = conversations?.find((c) => c.id === activeConv) ?? null;

  // Concrete questions that the course notes can answer, with or without an AI key.
  const starters = [
    { icon: Lightbulb, label: "What is a trial balance?", prompt: "What is a trial balance?" },
    { icon: ListChecks, label: "Explain the accounting equation", prompt: "Explain the accounting equation" },
    { icon: CalendarCheck, label: "What is price elasticity of demand?", prompt: "What is price elasticity of demand?" },
    { icon: MessageCircle, label: "What is a loop in Python?", prompt: "What is a loop in Python?" },
  ];

  // Scroll only the message list, never the page around it.
  useEffect(() => {
    const list = messagesListRef.current;
    if (list) list.scrollTop = list.scrollHeight;
  }, [messages, sending, starting, activeConv, messagesLoading]);

  const sendInConversation = async (convId: string, content: string) => {
    setSending(true);
    try {
      await aiApi.sendMessage(convId, content);
      await queryClient.invalidateQueries({ queryKey: ["ai-messages", convId] });
      await queryClient.invalidateQueries({ queryKey: ["ai-conversations"] });
    } catch (error) {
      toast.error(error instanceof Error ? error.message : "Unable to send your message. Please try again.");
    } finally {
      setSending(false);
    }
  };

  const startConversation = async (type: string, firstMessage?: string) => {
    if (starting) return;
    setStarting(true);
    setChatsOpen(false);
    try {
      const conv = await aiApi.createConversation({ assistant_type: type });
      setActiveConv(conv.id);
      queryClient.invalidateQueries({ queryKey: ["ai-conversations"] });
      setStarting(false);
      if (firstMessage) await sendInConversation(conv.id, firstMessage);
    } catch {
      setStarting(false);
      toast.error("Could not start a chat. Please try again.");
    }
  };

  const handleSend = () => {
    const text = input.trim();
    if (!text || !activeConv || sending) return;
    setInput("");
    sendInConversation(activeConv, text);
  };

  // A lesson can hand over a question with /ai?q=... — start a tutor chat and send it once.
  useEffect(() => {
    const q = searchParams.get("q");
    if (!q || autoSentRef.current) return;
    autoSentRef.current = true;
    startConversation("tutor", q).finally(() => router.replace("/ai", { scroll: false }));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [searchParams]);

  const deleteConversation = (id: string) => {
    aiApi
      .deleteConversation(id)
      .then(() => {
        queryClient.invalidateQueries({ queryKey: ["ai-conversations"] });
        if (activeConv === id) setActiveConv(null);
        toast.success("Chat deleted");
      })
      .catch(() => toast.error("Failed to delete chat"));
  };

  const chatList = (
    <div className="flex h-full flex-col">
      <div className="flex items-center justify-between gap-2 px-1 pb-3">
        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-ink-tertiary">Your chats</p>
        <button
          type="button"
          onClick={() => startConversation("tutor")}
          className="rounded-full p-1.5 text-coral-700 transition-colors hover:bg-coral-500/10 dark:text-coral-400"
          aria-label="Start a new chat"
          title="New chat"
        >
          <Plus className="h-4 w-4" aria-hidden="true" />
        </button>
      </div>
      <div className="flex-1 space-y-1 overflow-y-auto scrollbar-thin">
        {convLoading ? (
          <p className="px-1 py-3 text-sm text-ink-tertiary">Loading chats...</p>
        ) : conversations && conversations.length > 0 ? (
          conversations.map((conv) => {
            const isActive = activeConv === conv.id;
            return (
              <div
                key={conv.id}
                className={`group flex items-center gap-1 rounded-xl transition-colors ${
                  isActive
                    ? "bg-coral-500/10 text-ink dark:bg-coral-500/15"
                    : "text-ink-secondary hover:bg-surface-secondary"
                }`}
              >
                <button
                  type="button"
                  onClick={() => {
                    setActiveConv(conv.id);
                    setChatsOpen(false);
                  }}
                  aria-current={isActive ? "true" : undefined}
                  className="flex min-w-0 flex-1 items-center gap-2 px-3 py-2.5 text-left text-sm"
                >
                  <MessageSquare className={`h-4 w-4 flex-shrink-0 ${isActive ? "text-coral-700 dark:text-coral-400" : "text-ink-tertiary"}`} aria-hidden="true" />
                  <span className="truncate">{conv.title || assistantLabel(conv.assistant_type)}</span>
                </button>
                <button
                  type="button"
                  onClick={() => deleteConversation(conv.id)}
                  className="mr-1.5 flex-shrink-0 rounded-full p-1.5 text-ink-tertiary opacity-0 transition hover:bg-surface-tertiary hover:text-red-600 focus-visible:opacity-100 group-hover:opacity-100"
                  aria-label={`Delete chat ${conv.title || assistantLabel(conv.assistant_type)}`}
                >
                  <Trash2 className="h-3.5 w-3.5" aria-hidden="true" />
                </button>
              </div>
            );
          })
        ) : (
          <p className="px-1 py-3 text-sm text-ink-tertiary">No chats yet. Ask a question to begin.</p>
        )}
      </div>
    </div>
  );

  return (
    <div className="mx-auto flex min-h-0 w-full max-w-5xl flex-1 flex-col">
      <PageHeader
        className="mb-4 flex-shrink-0 lg:mb-5"
        title="AI Tutor"
        description="Ask about any lesson, concept or question. The tutor explains one step at a time, in simple words."
        actions={
          <>
            <Button
              variant="outline"
              size="sm"
              className="md:hidden"
              leftIcon={<PanelLeft className="h-4 w-4" />}
              onClick={() => setChatsOpen(true)}
            >
              Chats{conversations?.length ? ` (${conversations.length})` : ""}
            </Button>
            <Button
              size="sm"
              leftIcon={<Plus className="h-4 w-4" />}
              onClick={() => startConversation("tutor")}
              loading={starting && !sending}
            >
              New chat
            </Button>
          </>
        }
      />

      <div className="flex min-h-0 flex-1 overflow-hidden rounded-2xl border border-border bg-surface">
        {/* Chat history (desktop) */}
        <aside className="hidden w-64 flex-shrink-0 flex-col border-r border-border p-3 md:flex" aria-label="Chat history">
          {chatList}
        </aside>

        {/* Chat column */}
        <section className="flex min-h-0 min-w-0 flex-1 flex-col" aria-label="Chat">
          {activeConv ? (
            <>
              <div className="flex flex-shrink-0 items-center gap-2.5 border-b border-border px-4 py-3">
                <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                  <Sparkles className="h-4 w-4" />
                </span>
                <div className="min-w-0">
                  <p className="truncate text-sm font-medium text-ink">
                    {activeConversation?.title || assistantLabel(activeConversation?.assistant_type || "tutor")}
                  </p>
                  <p className="text-xs text-ink-tertiary">
                    {assistantLabel(activeConversation?.assistant_type || "tutor")} ·{" "}
                    {localMode ? "answers from your course notes" : "asks clarifying questions, shows steps"}
                  </p>
                </div>
              </div>

              <div
                ref={messagesListRef}
                data-testid="ai-message-list"
                className="min-h-0 flex-1 space-y-4 overflow-y-auto px-4 py-5 scrollbar-thin sm:px-6"
              >
                {messagesLoading && !messages ? (
                  <p className="text-sm text-ink-tertiary">Loading messages...</p>
                ) : messages && messages.length > 0 ? (
                  messages.map((msg) => (
                    <div key={msg.id} className={`flex gap-2.5 ${msg.role === "user" ? "justify-end" : "justify-start"}`}>
                      {msg.role !== "user" && (
                        <span className="mt-0.5 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                          <Sparkles className="h-4 w-4" />
                        </span>
                      )}
                      <div
                        className={`max-w-[85%] rounded-2xl px-4 py-3 sm:max-w-[78%] ${
                          msg.role === "user"
                            ? "rounded-br-md bg-coral-500 text-on-coral"
                            : "rounded-bl-md bg-surface-secondary dark:bg-white/[0.05]"
                        }`}
                      >
                        {msg.role === "user" ? (
                          <p className="whitespace-pre-wrap text-[15px] leading-relaxed">{msg.content}</p>
                        ) : (
                          <>
                            <AssistantText content={msg.content} />
                            <p
                              data-testid="ai-answer-mode"
                              className="mt-2 flex items-center gap-1 text-[11px] font-medium text-ink-tertiary"
                            >
                              {msg.mode === "local" ? (
                                <BookOpen className="h-3 w-3" aria-hidden="true" />
                              ) : (
                                <Sparkles className="h-3 w-3" aria-hidden="true" />
                              )}
                              {msg.mode === "local" ? "From your course notes" : "AI"}
                            </p>
                          </>
                        )}
                      </div>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-ink-tertiary">Ask your first question below.</p>
                )}
                {(sending || starting) && (
                  <div className="flex gap-2.5">
                    <span className="flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-full bg-coral-500/10 text-coral-700 dark:text-coral-400">
                      <Sparkles className="h-4 w-4 animate-pulse" aria-hidden="true" />
                    </span>
                    <div className="flex items-center gap-1 rounded-2xl rounded-bl-md bg-surface-secondary px-4 py-3.5 dark:bg-white/[0.05]" role="status" aria-label="Tutor is typing">
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-ink-tertiary" />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-ink-tertiary" style={{ animationDelay: "0.1s" }} />
                      <span className="h-1.5 w-1.5 animate-bounce rounded-full bg-ink-tertiary" style={{ animationDelay: "0.2s" }} />
                    </div>
                  </div>
                )}
              </div>

              <div className="flex-shrink-0 border-t border-border p-3 sm:p-4">
                <form
                  className="flex items-center gap-2"
                  onSubmit={(event) => {
                    event.preventDefault();
                    handleSend();
                  }}
                >
                  <input
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    placeholder="Ask the tutor anything..."
                    aria-label="Message the AI assistant"
                    className="h-12 flex-1 rounded-full border border-border bg-surface-secondary px-4 text-[15px] text-ink outline-none placeholder:text-ink-tertiary focus:border-coral-400 focus:ring-2 focus:ring-coral-500/30"
                  />
                  <Button
                    type="submit"
                    size="lg"
                    loading={sending}
                    disabled={!input.trim() || sending}
                    aria-label="Send message"
                    className="h-12 w-12 flex-shrink-0 p-0"
                  >
                    <Send className="h-5 w-5" aria-hidden="true" />
                  </Button>
                </form>
                <p className="mt-2 text-center text-[11px] text-ink-tertiary">
                  {localMode
                    ? "Answers come from your course notes. Check important facts with your textbook."
                    : "The tutor can make mistakes. Check important facts with your textbook."}
                </p>
              </div>
            </>
          ) : (
            <div className="flex min-h-0 flex-1 flex-col items-center justify-center overflow-y-auto px-5 py-8 text-center">
              <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-coral-500/10 text-coral-700 dark:text-coral-400" aria-hidden="true">
                <Sparkles className="h-6 w-6" />
              </span>
              <h2 className="mt-4 font-display text-2xl font-medium tracking-tight text-ink">
                What are you studying?
              </h2>
              <p className="mt-1.5 max-w-md text-sm leading-relaxed text-ink-secondary">
                {localMode
                  ? "Ask about a topic from your chapters. Answers come from your course notes and show the lesson to read next."
                  : "Pick a question to start, or type your own below. The tutor asks what you already know and explains one step at a time."}
              </p>
              {localMode && (
                <p
                  data-testid="ai-local-note"
                  className="mt-3 inline-flex items-center gap-1.5 rounded-full bg-coral-500/[0.08] px-3 py-1 text-xs font-medium text-coral-700 dark:text-coral-400"
                >
                  <BookOpen className="h-3.5 w-3.5" aria-hidden="true" /> Local mode: answers come from your course notes
                </p>
              )}

              <div className="mt-6 grid w-full max-w-lg gap-2.5">
                {starters.map((starter) => {
                  const Icon = starter.icon;
                  return (
                    <button
                      key={starter.label}
                      type="button"
                      onClick={() => startConversation("tutor", starter.prompt)}
                      disabled={starting}
                      className="flex items-center gap-3 rounded-2xl border border-border bg-surface px-4 py-3 text-left text-sm text-ink transition-colors hover:border-coral-300 hover:bg-coral-500/[0.04] disabled:opacity-60 dark:hover:border-coral-500/40"
                    >
                      <Icon className="h-4 w-4 flex-shrink-0 text-coral-700 dark:text-coral-400" aria-hidden="true" />
                      <span className="min-w-0 flex-1">{starter.label}</span>
                    </button>
                  );
                })}
              </div>

              <div className="mt-7 w-full max-w-lg">
                <p className="mb-2 text-[11px] font-semibold uppercase tracking-[0.14em] text-ink-tertiary">
                  Or choose a helper
                </p>
                <div className="flex flex-wrap justify-center gap-2">
                  {assistants.map((a) => {
                    const Icon = a.icon;
                    return (
                      <button
                        key={a.type}
                        type="button"
                        onClick={() => startConversation(a.type)}
                        disabled={starting}
                        title={a.desc}
                        className="inline-flex items-center gap-1.5 rounded-full px-3.5 py-1.5 text-[13px] font-medium text-ink-secondary ring-1 ring-inset ring-border transition-colors hover:text-ink hover:ring-coral-300 disabled:opacity-60 dark:hover:ring-coral-500/40"
                      >
                        <Icon className="h-3.5 w-3.5" aria-hidden="true" />
                        {a.label}
                      </button>
                    );
                  })}
                </div>
              </div>
            </div>
          )}

          {/* Input when there is no active chat yet */}
          {!activeConv && (
            <div className="flex-shrink-0 border-t border-border p-3 sm:p-4">
              <div className="flex items-center gap-2">
                <input
                  value={input}
                  disabled
                  placeholder="Pick a starter above, or press New chat to type a question"
                  aria-label="Message the AI assistant"
                  className="h-12 flex-1 rounded-full border border-border bg-surface-secondary px-4 text-[15px] text-ink placeholder:text-ink-tertiary"
                />
                <Button size="lg" className="h-12 w-12 flex-shrink-0 p-0" disabled aria-label="Send message">
                  <Send className="h-5 w-5" aria-hidden="true" />
                </Button>
              </div>
            </div>
          )}
        </section>
      </div>

      {/* Chats drawer (mobile) */}
      {chatsOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <div className="absolute inset-0 bg-black/50 backdrop-blur-sm" onClick={() => setChatsOpen(false)} aria-hidden="true" />
          <div
            role="dialog"
            aria-modal="true"
            aria-label="Your chats"
            className="absolute inset-x-0 bottom-0 max-h-[70vh] rounded-t-2xl border-t border-border bg-surface p-4"
          >
            <div className="mb-2 flex items-center justify-between">
              <p className="font-display text-lg font-medium text-ink">Your chats</p>
              <button
                type="button"
                onClick={() => setChatsOpen(false)}
                className="rounded-full p-2 text-ink-tertiary hover:bg-surface-tertiary"
                aria-label="Close chats"
              >
                <X className="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
            <div className="max-h-[52vh]">{chatList}</div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function AIPage() {
  return (
    <Suspense fallback={<PageLoader label="Opening the AI tutor" />}>
      <AIChat />
    </Suspense>
  );
}
