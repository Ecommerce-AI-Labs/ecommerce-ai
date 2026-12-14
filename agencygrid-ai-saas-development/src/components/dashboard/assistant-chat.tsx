"use client";

import { useEffect, useRef, useState, type FormEvent } from "react";
import { ArrowRight, BrainCircuit, CircleHelp, LoaderCircle, MessageSquareText, Plus, Send, Sparkles, WandSparkles } from "lucide-react";

type ChatMessage = { id?: string; role: "user" | "assistant"; content: string; createdAt?: string };
type Conversation = { id: string; title: string; createdAt: string; updatedAt: string };
const suggestedQuestions = [
  "Summarize the recorded orders and inventory in this workspace.",
  "What information is missing to calculate gross profit accurately?",
  "Which products are low or out of stock based on current records?",
  "What is the difference between order revenue and recorded financial revenue here?",
];

export function AssistantChat({ configured }: { configured: boolean }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    let active = true;
    fetch("/api/ai/conversations").then(async (response) => {
      const data = await response.json().catch(() => ({})) as { conversations?: Conversation[]; error?: string };
      if (!response.ok) throw new Error(data.error ?? "Conversation history could not be loaded.");
      if (active) setConversations(data.conversations ?? []);
    }).catch((caught: unknown) => { if (active) setError(caught instanceof Error ? caught.message : "Conversation history could not be loaded."); }).finally(() => { if (active) setLoadingHistory(false); });
    return () => { active = false; };
  }, []);

  useEffect(() => { scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" }); }, [messages, busy]);

  async function loadConversation(id: string) {
    setBusy(true);
    setError(null);
    try {
      const response = await fetch(`/api/ai/conversations/${id}`);
      const data = await response.json().catch(() => ({})) as { conversation?: Conversation; messages?: ChatMessage[]; error?: string };
      if (!response.ok) throw new Error(data.error ?? "Conversation could not be opened.");
      setConversationId(data.conversation?.id ?? id);
      setMessages(data.messages ?? []);
    } catch (caught) { setError(caught instanceof Error ? caught.message : "Conversation could not be opened."); }
    finally { setBusy(false); }
  }

  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const text = draft.trim();
    if (!text || busy || !configured) return;
    setError(null);
    setDraft("");
    setMessages((current) => [...current, { role: "user", content: text, id: `local-${Date.now()}` }]);
    setBusy(true);
    try {
      const response = await fetch("/api/ai/chat", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ conversationId, message: text }) });
      const data = await response.json().catch(() => ({})) as { conversationId?: string; message?: ChatMessage; error?: string };
      if (!response.ok) throw new Error(data.error ?? "The assistant is unavailable.");
      if (data.conversationId) setConversationId(data.conversationId);
      if (data.message) setMessages((current) => [...current, data.message!]);
      if (data.conversationId) {
        const listResponse = await fetch("/api/ai/conversations");
        if (listResponse.ok) {
          const list = await listResponse.json() as { conversations?: Conversation[] };
          setConversations(list.conversations ?? []);
        }
      }
    } catch (caught) { setError(caught instanceof Error ? caught.message : "The assistant could not complete this request."); }
    finally { setBusy(false); }
  }

  function startNew() {
    setConversationId(null);
    setMessages([]);
    setDraft("");
    setError(null);
  }

  return <section className="assistant-layout">
    <aside className="assistant-history-panel"><div className="flex items-center justify-between gap-2"><div><p className="dashboard-card-label">CONVERSATIONS</p><p className="mt-1 text-[10px] text-slate-500">Private to your account</p></div><button type="button" onClick={startNew} className="icon-button" aria-label="Start a new conversation" title="New conversation"><Plus size={16}/></button></div>
      <div className="mt-4 space-y-1.5">{loadingHistory && <p className="px-2 py-3 text-xs text-slate-500">Loading history…</p>}{!loadingHistory && conversations.length === 0 && <p className="px-2 py-3 text-xs leading-5 text-slate-500">Your saved conversations will appear here.</p>}{conversations.map((conversation) => <button key={conversation.id} type="button" onClick={() => loadConversation(conversation.id)} className={`conversation-link ${conversationId === conversation.id ? "conversation-link-active" : ""}`}><MessageSquareText size={14}/><span>{conversation.title}</span></button>)}</div>
    </aside>
    <div className="assistant-panel">
      <header className="assistant-panel-header"><span className="assistant-icon"><BrainCircuit size={17}/></span><div className="min-w-0 flex-1"><h2 className="font-display text-sm font-semibold text-white">AgencyGrid Assistant</h2><p className="mt-1 text-[10px] text-slate-500">Grounded in actual workspace records</p></div><span className={`assistant-status ${configured ? "assistant-status-ready" : ""}`}><i/>{configured ? "Provider configured" : "Setup required"}</span></header>
      {!configured && <div className="assistant-config-notice"><CircleHelp size={17}/><div><p className="text-xs font-medium text-slate-200">AI is not connected in this environment</p><p className="mt-1 text-[10px] leading-5 text-slate-400">Set AI_API_KEY, AI_BASE_URL, and AI_MODEL on the server. No secret belongs in a browser variable. The assistant will not create a response until a provider is available.</p></div></div>}
      <div className="assistant-thread" ref={scrollRef} aria-live="polite" aria-label="Conversation messages">
        {messages.length === 0 && <div className="assistant-welcome"><span className="grid h-12 w-12 place-items-center rounded-2xl border border-cyan-300/15 bg-cyan-300/[.06] text-cyan-200"><WandSparkles size={23}/></span><h3 className="font-display mt-4 text-xl font-semibold text-white">Ask about your business.</h3><p className="mt-2 max-w-md text-xs leading-6 text-slate-400">Answers use only actual records in your authenticated workspace. Missing information is stated, not estimated.</p><div className="mt-6 grid w-full max-w-[640px] gap-2 sm:grid-cols-2">{suggestedQuestions.map((question) => <button type="button" className="suggested-question" key={question} onClick={() => setDraft(question)}><Sparkles size={13}/><span>{question}</span><ArrowRight size={13}/></button>)}</div></div>}
        {messages.map((message, index) => <article key={message.id ?? `${message.role}-${index}`} className={`chat-message chat-message-${message.role}`}><span className="chat-message-icon">{message.role === "assistant" ? <BrainCircuit size={14}/> : <span>YOU</span>}</span><div className="chat-message-body"><p className="chat-message-role">{message.role === "assistant" ? "AGENCYGRID" : "YOU"}</p><p className="chat-message-content">{message.content}</p></div></article>)}
        {busy && <div className="chat-message chat-message-assistant"><span className="chat-message-icon"><BrainCircuit size={14}/></span><div className="chat-message-body"><p className="chat-message-role">AGENCYGRID</p><p className="flex items-center gap-2 text-xs text-slate-400"><LoaderCircle size={13} className="animate-spin"/>Checking workspace records…</p></div></div>}
        {error && <div className="dashboard-inline-error mx-auto my-4 w-full max-w-[700px]" role="alert">{error}</div>}
      </div>
      <form className="assistant-composer" onSubmit={send}><label className="sr-only" htmlFor="assistant-question">Ask a question about your workspace</label><textarea id="assistant-question" value={draft} onChange={(event) => setDraft(event.target.value)} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); event.currentTarget.form?.requestSubmit(); } }} rows={2} maxLength={2000} placeholder={configured ? "Ask about actual revenue, inventory, or business records…" : "Connect an AI provider to enable questions…"} disabled={!configured || busy}/><div className="assistant-composer-footer"><span>Shift + Enter for a new line · answers may be incomplete if inputs are missing</span><button type="submit" className="assistant-send" aria-label="Send message" disabled={!configured || busy || !draft.trim()}>{busy ? <LoaderCircle size={15} className="animate-spin"/> : <Send size={15}/>}</button></div></form>
      <p className="assistant-disclaimer">AI responses are generated from the records supplied to the model. Review sources and verify important decisions. No external model is configured until explicitly enabled.</p>
    </div>
  </section>;
}
