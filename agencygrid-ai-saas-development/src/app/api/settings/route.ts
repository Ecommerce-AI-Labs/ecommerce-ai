import { and, eq, isNull } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { integrationConnections, profiles, subscriptions, workspaces } from "@/db/schema";
import { canAdminWorkspace, requireApiWorkspace } from "@/lib/api-auth";
import { settingsSchema } from "@/lib/settings-schema";
import { isSameOriginRequest } from "@/lib/security";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  const [profileRows, workspaceRows, subscriptionRows, connections] = await Promise.all([
    db.select({ fullName: profiles.fullName, email: profiles.email, countryCode: profiles.countryCode }).from(profiles).where(eq(profiles.id, access.user.id)).limit(1),
    db.select({ id: workspaces.id, name: workspaces.name, type: workspaces.type, countryCode: workspaces.countryCode, currencyCode: workspaces.currencyCode }).from(workspaces).where(and(eq(workspaces.id, access.workspace.id), isNull(workspaces.archivedAt))).limit(1),
    db.select({ planId: subscriptions.planId, status: subscriptions.status, currentPeriodEnd: subscriptions.currentPeriodEnd }).from(subscriptions).where(eq(subscriptions.workspaceId, access.workspace.id)).limit(1),
    db.select({ provider: integrationConnections.provider, status: integrationConnections.status, connectedAt: integrationConnections.connectedAt, lastSyncAt: integrationConnections.lastSyncAt }).from(integrationConnections).where(eq(integrationConnections.workspaceId, access.workspace.id)),
  ]);
  return NextResponse.json({ profile: profileRows[0] ?? null, workspace: workspaceRows[0] ?? null, subscription: subscriptionRows[0] ?? null, connections, role: access.workspace.role });
}

export async function PATCH(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = settingsSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the settings." }, { status: 400 });
  if (!canAdminWorkspace(access.workspace.role)) return NextResponse.json({ error: "Only a workspace owner or administrator can edit business settings." }, { status: 403 });

  try {
    await db.transaction(async (tx) => {
      await tx.update(profiles).set({ fullName: parsed.data.fullName, countryCode: parsed.data.countryCode || null, updatedAt: new Date() }).where(eq(profiles.id, access.user.id));
      await tx.update(workspaces).set({
        name: parsed.data.workspaceName,
        countryCode: parsed.data.countryCode || null,
        currencyCode: parsed.data.currencyCode || null,
        updatedAt: new Date(),
      }).where(eq(workspaces.id, access.workspace.id));
    });
    return NextResponse.json({ ok: true });
  } catch (error) {
    console.error("settings update failed", error);
    return NextResponse.json({ error: "Settings could not be saved." }, { status: 500 });
  }
}
