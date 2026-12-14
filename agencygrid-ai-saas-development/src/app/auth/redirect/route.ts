import { NextResponse, type NextRequest } from "next/server";
import { getProfileSetup, getVerifiedUser, resolveWorkspaceMembership } from "@/lib/auth";

export const dynamic = "force-dynamic";

export async function GET(request: NextRequest) {
  const user = await getVerifiedUser();
  if (!user) return NextResponse.redirect(new URL("/signin?status=session-required", request.url));

  try {
    const profile = await getProfileSetup(user.id);
    if (!profile?.onboardingCompleted) return NextResponse.redirect(new URL("/onboarding", request.url));
    const workspace = await resolveWorkspaceMembership(user.id);
    if (!workspace) return NextResponse.redirect(new URL("/onboarding?status=workspace-required", request.url));
    return NextResponse.redirect(new URL("/dashboard", request.url));
  } catch {
    return NextResponse.redirect(new URL("/onboarding?status=setup-required", request.url));
  }
}
