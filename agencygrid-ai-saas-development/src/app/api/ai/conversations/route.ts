import { and, desc, eq } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { conversations } from "@/db/schema";
import { requireApiWorkspace } from "@/lib/api-auth";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const rows = await db.select({ id: conversations.id, title: conversations.title, createdAt: conversations.createdAt, updatedAt: conversations.updatedAt })
    .from(conversations).where(and(eq(conversations.workspaceId, access.workspace.id), eq(conversations.createdBy, access.user.id)))
    .orderBy(desc(conversations.updatedAt)).limit(30);
  return NextResponse.json({ conversations: rows });
}
