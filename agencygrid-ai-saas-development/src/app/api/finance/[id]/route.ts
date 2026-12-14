import { and, eq } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { financialTransactions } from "@/db/schema";
import { canAdminWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { isSameOriginRequest, isValidUuid } from "@/lib/security";

export const dynamic = "force-dynamic";

type RouteContext = { params: Promise<{ id: string }> };

export async function DELETE(request: NextRequest, context: RouteContext) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (!canAdminWorkspace(access.workspace.role)) return NextResponse.json({ error: "Only workspace owners and administrators can remove financial records." }, { status: 403 });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid transaction identifier." }, { status: 400 });
  const [record] = await db.delete(financialTransactions).where(and(
    eq(financialTransactions.id, id), eq(financialTransactions.workspaceId, access.workspace.id), eq(financialTransactions.isEstimate, false),
  )).returning({ id: financialTransactions.id });
  if (!record) return NextResponse.json({ error: "Transaction not found in this workspace." }, { status: 404 });
  return NextResponse.json({ ok: true });
}
