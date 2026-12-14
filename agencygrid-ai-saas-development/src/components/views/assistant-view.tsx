"use client";

import { FormEvent, useRef, useState } from "react";
import {
  ArrowUp,
  BarChart3,
  Box,
  Check,
  ChevronDown,
  Clock3,
  FileText,
  Lightbulb,
  MessageSquareText,
  Paperclip,
  Plus,
  Search,
  Send,
  Sparkles,
  X,
} from "lucide-react";
import { Button, StatusPill } from "@/components/ui";
import { formatCurrency, type PageId } from "@/lib/mock-data";

type AnswerKind = "profit" | "product" | "marketing" | "inventory" | "forecast" | "general";
type ChatMessage = { role: "assistant" | "user"; content: string; time: string; kind?: AnswerKind; attached?: string };
type AssistantProps = { onToast: (message: string) => void; onNavigate: (page: PageId) => void };

const suggestedQuestions = [
  "How much profit did we make this month?",
  "Which products have the highest margins?",
  "Which ad campaign is performing best?",
  "What should I reorder this week?",
  "Forecast revenue for the next 3 months",
  "How can we improve customer retention?",
];

const history = [
  { title: "May performance review", category: "Finance", time: "Today, 9:42 AM" },
  { title: "Campaign efficiency check", category: "Marketing", time: "Yesterday" },
  { title: "Inventory reorder planning", category: "Operations", time: "May 14" },
  { title: "Customer retention ideas", category: "Customers", time: "May 12" },
];

function classify(question: string): AnswerKind {
  const text = question.toLowerCase();
  if (text.includes("profit") || text.includes("revenue") || text.includes("financial")) return "profit";
  if (text.includes("product") || text.includes("margin") || text.includes("best sell")) return "product";
  if (text.includes("campaign") || text.includes("advert") || text.includes("marketing") || text.includes("roas")) return "marketing";
  if (text.includes("stock") || text.includes("reorder") || text.includes("inventory")) return "inventory";
  if (text.includes("forecast") || text.includes("next 3") || text.includes("next three")) return "forecast";
  return "general";
}

function responseFor(kind: AnswerKind) {
  const responses: Record<AnswerKind, string> = {
    profit: "Across all stores, revenue is $284,592 for the selected period. Net profit is $68,412, up 9.4% versus the previous period, with a 24.1% net margin. The improvement is strongest in the online store and is partially offset by higher fulfilment costs.",
    product: "Field Notes — Set of 3 is currently the margin leader at 68.1%, with $24,820 in revenue and 924 units sold. Everyday Carry Backpack contributes the most revenue at $42,860. Studio Desk Organizer is the only top-six product with declining growth.",
    marketing: "Weekend Edit · Retargeting has the strongest return at 5.40x ROAS and the lowest acquisition cost ($16.20). Spring Refresh · Prospecting is also scaling well at 5.15x. TikTok’s Brand Discovery campaign is at 3.03x and is worth reviewing before the next budget cycle.",
    inventory: "Three products need attention. Alpine Insulated Bottle is out of stock; Studio Desk Organizer has 14 units against a reorder point of 40; Canvas Utility Pouch has 22 units and 11 reserved. Replenishing the bottle first protects the most near-term demand.",
    forecast: "Based on the current seasonal trend, revenue is expected to grow from $285k this month to approximately $358k by September. The central scenario assumes stable conversion and a moderate 6% monthly growth rate. The confidence range widens from ±7% to ±14% over the forecast period.",
    general: "Business health is steady and trending up. Revenue has grown 12.8%, profit 9.4%, and returning customer rate is now 38.6%. The clearest near-term actions are protecting at-risk inventory and reviewing the underperforming TikTok prospecting campaign.",
  };
  return responses[kind];
}

function detailFor(kind: AnswerKind) {
  const details: Record<AnswerKind, string[]> = {
    profit: ["Revenue  $284,592  +12.8%", "Gross profit  $151,889  +14.2%", "Operating costs  $83,477  +8.6%"],
    product: ["Field Notes · 68.1% margin", "Everyday Carry · $42.9k revenue", "Studio Organizer · growth needs attention"],
    marketing: ["Retargeting  5.40x ROAS", "Prospecting  5.15x ROAS", "TikTok Video  3.03x ROAS"],
    inventory: ["Alpine Bottle · 0 units · out of stock", "Studio Organizer · 14 units · reorder at 40", "Canvas Pouch · 22 units · reorder at 36"],
    forecast: ["June  $302k expected", "July  $318k expected", "September  $358k expected"],
    general: ["Net profit margin  24.1%", "Returning customer rate  38.6%", "3 inventory alerts need review"],
  };
  return details[kind];
}

function pageFor(kind: AnswerKind): PageId {
  if (kind === "profit") return "financial";
  if (kind === "product") return "products";
  if (kind === "marketing") return "marketing";
  if (kind === "inventory") return "inventory-ai";
  if (kind === "forecast") return "forecasting";
  return "business-manager";
}

export function AssistantView({ onToast, onNavigate }: AssistantProps) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    { role: "assistant", content: "Good morning, Olivia. I’ve reviewed the latest Northstar data. Revenue is growing steadily, and I’ve flagged three things worth your attention today. What would you like to dig into?", time: "9:42 AM" },
  ]);
  const [question, setQuestion] = useState("");
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState("All conversations");
  const [attachment, setAttachment] = useState("");
  const [thinking, setThinking] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);

  const sendQuestion = (text = question) => {
    const trimmed = text.trim();
    if (!trimmed || thinking) return;
    const kind = classify(trimmed);
    const userMessage: ChatMessage = { role: "user", content: trimmed, time: "Just now", attached: attachment || undefined };
    setMessages((current) => [...current, userMessage]);
    setQuestion("");
    setAttachment("");
    setThinking(true);
    window.setTimeout(() => {
      setMessages((current) => [...current, { role: "assistant", content: responseFor(kind), time: "Just now", kind }]);
      setThinking(false);
    }, 650);
  };

  const submit = (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    sendQuestion();
  };

  const newConversation = () => {
    setMessages([{ role: "assistant", content: "New conversation started. I’m ready to help you understand your business. What would you like to explore?", time: "Just now" }]);
    setQuestion("");
    onToast("New conversation started");
  };

  const filteredHistory = history.filter((item) => item.title.toLowerCase().includes(query.toLowerCase()) && (category === "All conversations" || item.category === category));

  return (
    <div className="assistant-view">
      <div className="assistant-sidebar">
        <div className="assistant-sidebar-top"><div><p className="eyebrow">WORKSPACE</p><strong>Conversations</strong></div><span className="assistant-count">12</span></div>
        <Button variant="primary" size="sm" className="new-chat-button" icon={<Plus size={15} />} onClick={newConversation}>New conversation</Button>
        <label className="assistant-search"><Search size={14} /><input value={query} onChange={(event) => setQuery(event.target.value)} placeholder="Search conversations" /></label>
        <div className="assistant-filter-label">FILTER BY</div>
        <div className="assistant-category-wrap"><button type="button" className="assistant-category" onClick={() => setCategory(category === "All conversations" ? "Finance" : "All conversations")}><span><MessageSquareText size={14} /> {category}</span><ChevronDown size={13} /></button></div>
        <div className="assistant-history-label">RECENT</div>
        <div className="assistant-history-list">
          {filteredHistory.map((item, index) => <button type="button" className={`assistant-history-item ${index === 0 ? "selected" : ""}`} key={item.title} onClick={() => { setMessages([{ role: "assistant", content: `${item.title} — here is the latest context from your sample workspace. Ask a follow-up and I’ll break down the numbers.`, time: item.time }]); onToast(`Opened “${item.title}”`); }}><span className="history-icon"><MessageSquareText size={14} /></span><span><strong>{item.title}</strong><small>{item.time}</small></span></button>)}
          {filteredHistory.length === 0 && <p className="history-empty">No conversations match your search.</p>}
        </div>
        <div className="assistant-history-footer"><span className="assistant-avatar">OL</span><span><strong>Olivia Lane</strong><small>Workspace owner</small></span><ChevronDown size={14} /></div>
      </div>

      <section className="assistant-main">
        <div className="assistant-chat-header">
          <div><div className="assistant-title-row"><span className="assistant-spark"><Sparkles size={16} /></span><h2>Business analyst</h2><StatusPill tone="positive" dot>Ready</StatusPill></div><p>Grounded in your workspace data · Sample insights</p></div>
          <div className="assistant-header-actions"><button type="button" className="assistant-header-button" onClick={() => onToast("Conversation link copied to clipboard")}><span className="share-glyph">↗</span> Share</button><button type="button" className="assistant-header-button icon-only" aria-label="Conversation options" onClick={() => onToast("Conversation options opened")}><span>···</span></button></div>
        </div>

        <div className="assistant-messages" aria-live="polite">
          <div className="conversation-date"><span /> TODAY, MAY 16 <span /></div>
          {messages.map((message, index) => (
            <article className={`chat-message message-${message.role}`} key={`${message.time}-${index}`}>
              {message.role === "assistant" && <span className="message-avatar"><Sparkles size={15} /></span>}
              <div className="message-content-wrap">
                <div className="message-author-line"><strong>{message.role === "assistant" ? "Northstar Intelligence" : "You"}</strong><span>{message.time}</span></div>
                <div className="message-bubble"><p>{message.content}</p>{message.attached && <div className="attached-file"><FileText size={13} />{message.attached}<Check size={12} /></div>}</div>
                {message.kind && <>
                  <div className="assistant-response-data">
                    {message.kind === "profit" && <div className="response-summary-grid"><span><small>Net profit</small><strong>$68,412</strong><em className="positive-text">↑ 9.4%</em></span><span><small>Net margin</small><strong>24.1%</strong><em className="positive-text">↑ 1.4 pp</em></span><span><small>Revenue</small><strong>$284.6k</strong><em className="positive-text">↑ 12.8%</em></span></div>}
                    <div className="response-detail-list">{detailFor(message.kind).map((detail) => <div key={detail}><span className="response-check"><Check size={11} /></span>{detail}</div>)}</div>
                  </div>
                  <button className="assistant-open-link" type="button" onClick={() => onNavigate(pageFor(message.kind!))}>Explore in {message.kind === "profit" ? "financial analytics" : message.kind === "product" ? "product analytics" : message.kind === "marketing" ? "marketing analytics" : message.kind === "inventory" ? "inventory intelligence" : message.kind === "forecast" ? "forecasting" : "business manager"}<ArrowUp size={12} /></button>
                  <div className="message-feedback"><button type="button" onClick={() => onToast("Thanks for the feedback")}>Helpful</button><span>·</span><button type="button" onClick={() => onToast("Response copied")}>Copy</button></div>
                </>}
              </div>
              {message.role === "user" && <span className="user-message-avatar">OL</span>}
            </article>
          ))}
          {thinking && <div className="thinking-row"><span className="message-avatar"><Sparkles size={14} /></span><div className="thinking-indicator"><i /><i /><i /> <span>Reviewing your business data</span></div></div>}
        </div>

        <div className="assistant-compose-area">
          {messages.length <= 2 && <div className="suggested-question-row">{suggestedQuestions.slice(0, 3).map((item) => <button type="button" key={item} onClick={() => sendQuestion(item)}><span><Lightbulb size={13} /></span>{item}<ArrowUp size={12} /></button>)}</div>}
          <form className="assistant-composer" onSubmit={submit}>
            {attachment && <div className="attachment-preview"><FileText size={13} />{attachment}<button type="button" aria-label="Remove attachment" onClick={() => setAttachment("")}><X size={12} /></button></div>}
            <textarea value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask anything about your business…" rows={2} onKeyDown={(event) => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); sendQuestion(); } }} />
            <div className="composer-toolbar"><div className="composer-tools"><button type="button" aria-label="Attach a file" onClick={() => fileInput.current?.click()}><Paperclip size={15} /></button><input ref={fileInput} type="file" accept=".csv,.pdf,.xlsx,.png,.jpg" hidden onChange={(event) => { const file = event.target.files?.[0]; if (file) { setAttachment(file.name); onToast(`${file.name} attached`); } }} /><span className="composer-tool-divider" /><button type="button" onClick={() => onToast("Charts and tables are included in supported answers")}><BarChart3 size={15} /> Data view</button><span className="assistant-source-note">Sample workspace · May 2025</span></div><button className="send-button" type="submit" disabled={!question.trim()} aria-label="Send message"><Send size={15} /></button></div>
          </form>
          <p className="assistant-disclaimer">AI answers use sample workspace data and may not reflect live connected accounts.</p>
        </div>
      </section>

      <aside className="assistant-context">
        <div className="context-card-header"><div><p className="eyebrow">YOUR BUSINESS</p><strong>Northstar Supply</strong></div><button type="button" aria-label="Context options" onClick={() => onToast("Business context settings opened")}>···</button></div>
        <div className="context-health"><span className="health-ring"><span>82</span></span><div><strong>In good shape</strong><p>Business health score</p><span className="health-change"><ArrowUp size={12} /> 4 points this month</span></div></div>
        <div className="context-stats"><div><span>Revenue</span><strong>$284.6k</strong><em>↑ 12.8%</em></div><div><span>Net profit</span><strong>$68.4k</strong><em>↑ 9.4%</em></div><div><span>Orders</span><strong>3,284</strong><em>↑ 8.6%</em></div></div>
        <div className="context-divider" />
        <div className="context-section-head"><strong>Worth exploring</strong><span>3</span></div>
        <button className="context-suggestion" type="button" onClick={() => sendQuestion("What should I reorder this week?")}><span className="suggestion-icon suggestion-amber"><Box size={14} /></span><span><strong>3 products need a reorder</strong><small>Prevent missed sales this week</small></span><ArrowUp size={13} /></button>
        <button className="context-suggestion" type="button" onClick={() => sendQuestion("Which ad campaign is performing best?")}><span className="suggestion-icon suggestion-blue"><BarChart3 size={14} /></span><span><strong>Retargeting returns 5.40x</strong><small>Review campaign allocation</small></span><ArrowUp size={13} /></button>
        <button className="context-suggestion" type="button" onClick={() => sendQuestion("How can we improve customer retention?")}><span className="suggestion-icon suggestion-green"><Clock3 size={14} /></span><span><strong>Repeat rate up 2.1 points</strong><small>Retention is trending up</small></span><ArrowUp size={13} /></button>
        <div className="context-connected"><span className="connected-indicator" /><span>Workspace sample data</span><button type="button" onClick={() => onNavigate("integrations")}>Sources</button></div>
      </aside>
    </div>
  );
}
