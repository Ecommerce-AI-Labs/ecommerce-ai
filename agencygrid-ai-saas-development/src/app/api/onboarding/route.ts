import { and, eq, isNull } from "drizzle-orm";
import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { profiles, workspaceMembers, workspaces } from "@/db/schema";
import { getVerifiedUser } from "@/lib/auth";
import { onboardingSchema } from "@/lib/onboarding-schema";
import { isSameOriginRequest } from "@/lib/security";

export const dynamic = "force-dynamic";

export async function POST(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  const user = await getVerifiedUser();
  if (!user) return NextResponse.json({ error: "Sign in to finish workspace setup." }, { status: 401 });
  if (!user.email) return NextResponse.json({ error: "A verified email address is required." }, { status: 400 });

  let body: unknown;
  try {
    body = await request.json();
  } catch {
    return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 });
  }
  const parsed = onboardingSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Review your workspace details." }, { status: 400 });
  const data = parsed.data;
  const slugBase = data.businessName.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 55) || "workspace";
  const slug = `${slugBase}-${crypto.randomUUID().slice(0, 6)}`;

  try {
    const result = await db.transaction(async (tx) => {
      const [profile] = await tx.select({ onboardingCompleted: profiles.onboardingCompleted }).from(profiles).where(eq(profiles.id, user.id)).limit(1);
      if (profile?.onboardingCompleted) return { completed: true, workspaceId: null as string | null };

      await tx.insert(profiles).values({
        id: user.id,
        email: user.email!,
        fullName: data.fullName,
        accountType: data.accountType,
        countryCode: data.countryCode || null,
        currencyCode: data.currencyCode || null,
        onboardingCompleted: true,
        updatedAt: new Date(),
      }).onConflictDoUpdate({
        target: profiles.id,
        set: {
          email: user.email!,
          fullName: data.fullName,
          accountType: data.accountType,
          countryCode: data.countryCode || null,
          currencyCode: data.currencyCode || null,
          onboardingCompleted: true,
          updatedAt: new Date(),
        },
      });

      const [existingWorkspace] = await tx.select({ id: workspaces.id }).from(workspaces)
        .where(and(eq(workspaces.ownerId, user.id), isNull(workspaces.archivedAt))).limit(1);
      let workspaceId: string;
      if (existingWorkspace) {
        workspaceId = existingWorkspace.id;
        await tx.update(workspaces).set({
          name: data.businessName,
          type: data.accountType,
          businessType: data.businessType,
          businessSize: data.businessSize,
          ecommercePlatform: data.ecommercePlatform,
          countryCode: data.countryCode || null,
          currencyCode: data.currencyCode || null,
          goals: data.goals,
          updatedAt: new Date(),
        }).where(eq(workspaces.id, existingWorkspace.id));
      } else {
        const [created] = await tx.insert(workspaces).values({
          ownerId: user.id,
          name: data.businessName,
          slug,
          type: data.accountType,
          businessType: data.businessType,
          businessSize: data.businessSize,
          ecommercePlatform: data.ecommercePlatform,
          countryCode: data.countryCode || null,
          currencyCode: data.currencyCode || null,
          goals: data.goals,
        }).returning({ id: workspaces.id });
        workspaceId = created.id;
      }

      await tx.insert(workspaceMembers).values({
        workspaceId,
        profileId: user.id,
        role: "owner",
        status: "active",
      }).onConflictDoUpdate({
        target: [workspaceMembers.workspaceId, workspaceMembers.profileId],
        set: { role: "owner", status: "active", updatedAt: new Date() },
      });
      return { completed: false, workspaceId };
    });

    return NextResponse.json({ ok: true, alreadyCompleted: result.completed, workspaceId: result.workspaceId });
  } catch (error) {
    console.error("onboarding transaction failed", error);
    return NextResponse.json({ error: "Workspace setup could not be saved. Check the database migration and try again." }, { status: 500 });
  }
}
