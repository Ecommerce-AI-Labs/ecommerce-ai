import { and, count, desc, eq, isNull, sql, sum } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { z } from "zod";
import { db } from "@/db";
import { conversationMessages, conversations, financialTransactions, orders, products } from "@/db/schema";
import { requireApiWorkspace } from "@/lib/api-auth";
import { isSameOriginRequest, isValidUuid } from "@/lib/security";

export const dynamic = "force-dynamic";
const chatSchema = z.object({ conversationId: z.string().optional(), message: z.string().trim().min(2).max(2000) });

type ChatMessage = { role: "user" | "assistant"; content: string };

function providerConfig() {
  const apiKey = process.env.AI_API_KEY;
  const baseUrl = process.env.AI_BASE_URL?.trim();
  const model = process.env.AI_MODEL?.trim();
  if (!apiKey || !baseUrl || !model) return null;
  let endpoint: URL;
  try {
    endpoint = new URL(`${baseUrl.replace(/\/+$/, "")}/chat/completions`);
  } catch {
    return null;
  }
  if (process.env.NODE_ENV === "production" && endpoint.protocol !== "https:") return null;
  return { apiKey, endpoint, model };
}

export async function POST(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const provider = providerConfig();
  if (!provider) return NextResponse.json({ error: "AI is not configured. Set a server-side AI_API_KEY, AI_BASE_URL, and AI_MODEL to enable grounded responses." }, { status: 503 });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = chatSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Enter a question." }, { status: 400 });
  if (parsed.data.conversationId && !isValidUuid(parsed.data.conversationId)) return NextResponse.json({ error: "Invalid conversation identifier." }, { status: 400 });

  try {
    const workspaceId = access.workspace.id;
    const currencyCode = access.workspace.currencyCode;
    const orderConditions = [eq(orders.workspaceId, workspaceId), eq(orders.isEstimate, false), sql`${orders.status} <> 'cancelled'`];
    if (currencyCode) orderConditions.push(eq(orders.currencyCode, currencyCode));
    const productConditions = [eq(products.workspaceId, workspaceId), isNull(products.archivedAt), eq(products.trackInventory, true)];
    const financeConditions = [eq(financialTransactions.workspaceId, workspaceId), eq(financialTransactions.isEstimate, false)];
    if (currencyCode) financeConditions.push(eq(financialTransactions.currencyCode, currencyCode));
    const [orderRows, inventoryRows, financeRows] = await Promise.all([
      db.select({ count: count(), revenue: sum(orders.total) }).from(orders).where(and(...orderConditions)),
      db.select({ count: count(), low: sql<number>`count(*) filter (where ${products.quantity} > 0 and ${products.quantity} <= ${products.lowStockThreshold})`, out: sql<number>`count(*) filter (where ${products.quantity} = 0)` })
        .from(products).where(and(...productConditions)),
      db.select({ revenue: sql<string>`coalesce(sum(${financialTransactions.amount}) filter (where ${financialTransactions.type} = 'revenue'), 0)`, expenses: sql<string>`coalesce(sum(${financialTransactions.amount}) filter (where ${financialTransactions.type} = 'expense'), 0)`, count: count() })
        .from(financialTransactions).where(and(...financeConditions)),
    ]);

    const orderCount = Number(orderRows[0]?.count ?? 0);
    const inventory = inventoryRows[0];
    const finance = financeRows[0];
    const snapshot = {
      workspace: { name: access.workspace.name, type: access.workspace.type, currency: currencyCode },
      sourceNote: "Only actual, non-estimated records visible to this authenticated workspace are included. Missing inputs are null; do not infer them.",
      orders: { count: orderCount, recordedRevenue: currencyCode && orderCount ? Number(orderRows[0]?.revenue ?? 0) : null, currency: currencyCode },
      inventory: { trackedProducts: Number(inventory?.count ?? 0), lowStockProducts: Number(inventory?.low ?? 0), outOfStockProducts: Number(inventory?.out ?? 0) },
      financialTransactions: { recordCount: Number(finance?.count ?? 0), recordedRevenue: currencyCode ? Number(finance?.revenue ?? 0) : null, recordedExpenses: currencyCode ? Number(finance?.expenses ?? 0) : null, currency: currencyCode },
      unavailableInputs: ["traffic or sessions", "ad spend and attributed acquisition", "complete order line-item cost mapping", "external integration freshness"],
    };

    let conversationId = parsed.data.conversationId;
    if (conversationId) {
      const [existing] = await db.select({ id: conversations.id }).from(conversations).where(and(
        eq(conversations.id, conversationId), eq(conversations.workspaceId, workspaceId), eq(conversations.createdBy, access.user.id),
      )).limit(1);
      if (!existing) return NextResponse.json({ error: "Conversation not found." }, { status: 404 });
    } else {
      const [created] = await db.insert(conversations).values({
        workspaceId,
        createdBy: access.user.id,
        title: parsed.data.message.slice(0, 90),
      }).returning({ id: conversations.id });
      conversationId = created.id;
    }

    await db.insert(conversationMessages).values({ conversationId, role: "user", content: parsed.data.message });
    const priorMessages = await db.select({ role: conversationMessages.role, content: conversationMessages.content })
      .from(conversationMessages).where(eq(conversationMessages.conversationId, conversationId)).orderBy(desc(conversationMessages.createdAt)).limit(12);
    const history: ChatMessage[] = priorMessages.reverse().map((item) => ({ role: item.role as ChatMessage["role"], content: item.content }));

    const response = await fetch(provider.endpoint, {
      method: "POST",
      headers: { Authorization: `Bearer ${provider.apiKey}`, "Content-Type": "application/json" },
      body: JSON.stringify({
        model: provider.model,
        temperature: 0.2,
        messages: [
          { role: "system", content: `You are AgencyGrid's business intelligence assistant. Answer only from the exact workspace snapshot below and prior conversation. Never fabricate numbers, current events, data sources, or comparisons. If the requested metric or input is absent, say exactly what is needed. Distinguish order revenue from separately recorded financial transactions; they may overlap and must not be summed. Describe calculations and currency. Snapshot: ${JSON.stringify(snapshot)}` },
          ...history,
        ],
      }),
      signal: AbortSignal.timeout(25_000),
      cache: "no-store",
    });
    if (!response.ok) {
      console.error("AI provider request failed", { status: response.status, model: provider.model });
      return NextResponse.json({ error: "The AI provider could not complete this request. Your question is saved in this conversation; try again later." }, { status: 502 });
    }

    const payload: unknown = await response.json();
    const content = typeof payload === "object" && payload !== null && "choices" in payload && Array.isArray(payload.choices)
      ? (payload.choices[0] as { message?: { content?: unknown } } | undefined)?.message?.content
      : null;
    if (typeof content !== "string" || !content.trim()) return NextResponse.json({ error: "The AI provider returned no answer. Try again." }, { status: 502 });

    const [assistantMessage] = await db.insert(conversationMessages).values({ conversationId, role: "assistant", content: content.trim().slice(0, 12000) }).returning({ id: conversationMessages.id, role: conversationMessages.role, content: conversationMessages.content, createdAt: conversationMessages.createdAt });
    await db.update(conversations).set({ updatedAt: new Date() }).where(eq(conversations.id, conversationId));
    return NextResponse.json({ conversationId, message: assistantMessage });
  } catch (error) {
    console.error("AI assistant request failed", error);
    if (error instanceof Error && error.name === "TimeoutError") return NextResponse.json({ error: "The AI provider timed out. Your question is saved; try again later." }, { status: 504 });
    return NextResponse.json({ error: "The assistant could not complete this request." }, { status: 500 });
  }
}
