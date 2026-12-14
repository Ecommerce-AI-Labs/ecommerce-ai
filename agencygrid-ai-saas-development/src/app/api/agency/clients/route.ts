import { and, asc, eq, isNull } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { agencyClients, workspaces } from "@/db/schema";
import { requireApiWorkspace } from "@/lib/api-auth";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const access = await requireApiWorkspace(request);
  if (!access.ok) return NextResponse.json({ error: access.error.message }, { status: access.error.status });
  if (access.workspace.type !== "agency") return NextResponse.json({ error: "This workspace is not an agency workspace." }, { status: 409 });
  const clients = await db.select({ id: workspaces.id, name: workspaces.name, type: workspaces.type, currencyCode: workspaces.currencyCode, linkedAt: agencyClients.createdAt })
    .from(agencyClients).innerJoin(workspaces, eq(agencyClients.clientWorkspaceId, workspaces.id))
    .where(and(eq(agencyClients.agencyWorkspaceId, access.workspace.id), isNull(agencyClients.archivedAt), isNull(workspaces.archivedAt)))
    .orderBy(asc(workspaces.name)).limit(250);
  return NextResponse.json({ clients, workspace: access.workspace });
}
