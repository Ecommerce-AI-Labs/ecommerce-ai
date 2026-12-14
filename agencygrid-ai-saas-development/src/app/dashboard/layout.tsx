import { redirect } from "next/navigation";
import { eq } from "drizzle-orm";
import { DashboardFrame } from "@/components/dashboard/dashboard-frame";
import { db } from "@/db";
import { profiles } from "@/db/schema";
import { getProfileSetup, getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";

export const dynamic = "force-dynamic";

export default async function DashboardLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  const user = await getVerifiedUser();
  if (!user) redirect("/signin?status=session-required");

  let profile;
  let setup;
  let workspace;
  try {
    [profile, setup, workspace] = await Promise.all([
      db.select({ fullName: profiles.fullName, email: profiles.email, accountType: profiles.accountType }).from(profiles).where(eq(profiles.id, user.id)).limit(1).then((rows) => rows[0]),
      getProfileSetup(user.id),
      resolveWorkspaceMembership(user.id),
    ]);
  } catch {
    redirect("/onboarding?status=database-setup-required");
  }

  if (!setup?.onboardingCompleted || !workspace) redirect("/onboarding?status=workspace-required");
  const fullName = profile?.fullName || (typeof user.user_metadata.full_name === "string" ? user.user_metadata.full_name : "AgencyGrid user");
  return <DashboardFrame userName={fullName} userEmail={profile?.email || user.email || ""} workspaceName={workspace.name} workspaceType={workspace.type}>{children}</DashboardFrame>;
}
