import { and, asc, eq } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { conversationMessages, conversations } from "@/db/schema";
import { requireApiWorkspace } from "@/lib/api-auth";
import { isValidUuid } from "@/lib/security";

export const dynamic = "force-dynamic";
type RouteContext = { params: Promise<{ id: string }> };

export async function GET(request: NextRequest, context: RouteContext) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const { id } = await context.params;
  if (!isValidUuid(id)) return NextResponse.json({ error: "Invalid conversation identifier." }, { status: 400 });
  const [conversation] = await db.select({ id: conversations.id, title: conversations.title }).from(conversations).where(and(
    eq(conversations.id, id), eq(conversations.workspaceId, access.workspace.id), eq(conversations.createdBy, access.user.id),
  )).limit(1);
  if (!conversation) return NextResponse.json({ error: "Conversation not found." }, { status: 404 });
  const messages = await db.select({ id: conversationMessages.id, role: conversationMessages.role, content: conversationMessages.content, createdAt: conversationMessages.createdAt })
    .from(conversationMessages).where(eq(conversationMessages.conversationId, id)).orderBy(asc(conversationMessages.createdAt)).limit(100);
  return NextResponse.json({ conversation, messages });
}
