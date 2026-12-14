import { and, asc, eq } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { profiles, workspaceMembers } from "@/db/schema";
import { requireApiWorkspace } from "@/lib/api-auth";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const members = await db.select({ id: profiles.id, fullName: profiles.fullName, email: profiles.email, role: workspaceMembers.role, status: workspaceMembers.status, joinedAt: workspaceMembers.createdAt })
    .from(workspaceMembers).innerJoin(profiles, eq(workspaceMembers.profileId, profiles.id))
    .where(and(eq(workspaceMembers.workspaceId, access.workspace.id), eq(workspaceMembers.status, "active")))
    .orderBy(asc(profiles.fullName)).limit(200);
  return NextResponse.json({ members, workspace: { id: access.workspace.id, name: access.workspace.name, type: access.workspace.type }, canManage: access.workspace.role === "owner" || access.workspace.role === "admin" });
}
