import "server-only";

import { and, asc, eq, isNull } from "drizzle-orm";
import { db } from "@/db";
import { profiles, workspaceMembers, workspaces } from "@/db/schema";
import { createSupabaseServerClient } from "@/lib/supabase/server";

export async function getVerifiedUser() {
  const supabase = await createSupabaseServerClient();
  if (!supabase) return null;

  try {
    const { data, error } = await supabase.auth.getUser();
    if (error || !data.user) return null;
    return data.user;
  } catch {
    return null;
  }
}

export type WorkspaceAccess = {
  id: string;
  name: string;
  type: "business" | "agency";
  currencyCode: string | null;
  role: "owner" | "admin" | "analyst" | "member" | "client";
};

export async function resolveWorkspaceMembership(userId: string, requestedWorkspaceId?: string | null): Promise<WorkspaceAccess | null> {
  const conditions = [
    eq(workspaceMembers.profileId, userId),
    eq(workspaceMembers.status, "active"),
    isNull(workspaces.archivedAt),
  ];
  if (requestedWorkspaceId) conditions.push(eq(workspaces.id, requestedWorkspaceId));

  const [membership] = await db
    .select({
      id: workspaces.id,
      name: workspaces.name,
      type: workspaces.type,
      currencyCode: workspaces.currencyCode,
      role: workspaceMembers.role,
    })
    .from(workspaceMembers)
    .innerJoin(workspaces, eq(workspaceMembers.workspaceId, workspaces.id))
    .where(and(...conditions))
    .orderBy(asc(workspaces.createdAt))
    .limit(1);

  return membership ?? null;
}

export async function getProfileSetup(userId: string) {
  const [profile] = await db
    .select({ onboardingCompleted: profiles.onboardingCompleted, accountType: profiles.accountType })
    .from(profiles)
    .where(eq(profiles.id, userId))
    .limit(1);
  return profile ?? null;
}
