import "server-only";

import type { NextRequest } from "next/server";
import { getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";
import { isValidUuid } from "@/lib/security";

export async function requireApiWorkspace(request: NextRequest) {
  const user = await getVerifiedUser();
  if (!user) return { ok: false as const, error: { message: "Sign in to access workspace data.", status: 401 } };

  const requestedId = request.nextUrl.searchParams.get("workspaceId");
  if (requestedId && !isValidUuid(requestedId)) {
    return { ok: false as const, error: { message: "Invalid workspace selection.", status: 400 } };
  }

  const workspace = await resolveWorkspaceMembership(user.id, requestedId);
  if (!workspace) return { ok: false as const, error: { message: "You do not have access to this workspace.", status: 403 } };
  return { ok: true as const, user, workspace };
}

export function canEditWorkspace(role: string) {
  return role === "owner" || role === "admin" || role === "member";
}

export function canAdminWorkspace(role: string) {
  return role === "owner" || role === "admin";
}
