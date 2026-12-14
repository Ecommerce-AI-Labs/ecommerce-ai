import { and, count, desc, eq, gte, sql, sum } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { financialTransactions } from "@/db/schema";
import { canAdminWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { createFinancialTransactionSchema } from "@/lib/finance-schema";
import { isSameOriginRequest } from "@/lib/security";

export const dynamic = "force-dynamic";

const ranges: Record<string, number> = { "7d": 7, "30d": 30, "90d": 90, "365d": 365 };

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });

  const period = request.nextUrl.searchParams.get("period") ?? "all";
  const conditions = [eq(financialTransactions.workspaceId, access.workspace.id), eq(financialTransactions.isEstimate, false)];
  if (access.workspace.currencyCode) conditions.push(eq(financialTransactions.currencyCode, access.workspace.currencyCode));
  if (ranges[period]) conditions.push(gte(financialTransactions.occurredAt, new Date(Date.now() - ranges[period] * 86_400_000)));

  try {
    const [summaryRows, items] = await Promise.all([
      db.select({
        revenue: sql<string>`coalesce(sum(${financialTransactions.amount}) filter (where ${financialTransactions.type} = 'revenue'), 0)`,
        expenses: sql<string>`coalesce(sum(${financialTransactions.amount}) filter (where ${financialTransactions.type} = 'expense'), 0)`,
        count: count(),
      }).from(financialTransactions).where(and(...conditions)),
      db.select().from(financialTransactions).where(and(...conditions)).orderBy(desc(financialTransactions.occurredAt)).limit(250),
    ]);
    const summary = summaryRows[0];
    return NextResponse.json({
      items,
      currencyCode: access.workspace.currencyCode,
      summary: access.workspace.currencyCode ? {
        revenue: Number(summary?.revenue ?? 0),
        expenses: Number(summary?.expenses ?? 0),
        recordedNet: Number(summary?.revenue ?? 0) - Number(summary?.expenses ?? 0),
        count: Number(summary?.count ?? 0),
      } : null,
      workspace: { id: access.workspace.id, name: access.workspace.name },
    });
  } catch (error) {
    console.error("financial summary query failed", error);
    return NextResponse.json({ error: "Financial records could not be loaded." }, { status: 500 });
  }
}

export async function POST(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canAdminWorkspace(access.workspace.role)) return NextResponse.json({ error: "Only workspace owners and administrators can add financial records." }, { status: 403 });
  if (!access.workspace.currencyCode) return NextResponse.json({ error: "Set your workspace currency in onboarding or settings before adding a financial record." }, { status: 409 });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = createFinancialTransactionSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the transaction details." }, { status: 400 });

  try {
    const [item] = await db.insert(financialTransactions).values({
      workspaceId: access.workspace.id,
      type: parsed.data.type,
      category: parsed.data.category,
      description: parsed.data.description || null,
      amount: parsed.data.amount.toFixed(2),
      currencyCode: access.workspace.currencyCode,
      isEstimate: false,
      source: "manual",
      occurredAt: new Date(parsed.data.occurredAt),
    }).returning();
    return NextResponse.json({ item }, { status: 201 });
  } catch (error) {
    console.error("financial transaction create failed", error);
    return NextResponse.json({ error: "The transaction could not be saved." }, { status: 500 });
  }
}
