import { redirect } from "next/navigation";
import { BrandMark } from "@/components/brand-mark";
import { OnboardingForm } from "@/components/onboarding/onboarding-form";
import { getProfileSetup, getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";

export const dynamic = "force-dynamic";

export default async function OnboardingPage() {
  const user = await getVerifiedUser();
  if (!user) redirect("/signin?status=session-required");
  try {
    const profile = await getProfileSetup(user.id);
    const workspace = await resolveWorkspaceMembership(user.id);
    if (profile?.onboardingCompleted && workspace) redirect("/dashboard");
  } catch {
    // Keep the form available; the save route will explain a database setup issue.
  }

  const metadataName = typeof user.user_metadata.full_name === "string" ? user.user_metadata.full_name : "";
  const metadataAccountType = user.user_metadata.account_type === "agency" ? "agency" : "business";
  return (
    <main className="auth-page min-h-screen px-4 py-8 sm:px-8 sm:py-12">
      <div className="auth-grid-layer pointer-events-none fixed inset-0" aria-hidden="true" />
      <header className="relative z-10 mx-auto mb-10 flex max-w-[1200px] items-center gap-2.5"><BrandMark /><span className="font-display text-[17px] font-semibold text-white">AgencyGrid</span></header>
      <div className="relative z-10"><OnboardingForm initialName={metadataName} initialAccountType={metadataAccountType} /></div>
    </main>
  );
}
