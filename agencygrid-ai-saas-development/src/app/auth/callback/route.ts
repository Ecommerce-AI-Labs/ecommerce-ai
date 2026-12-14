import { NextResponse, type NextRequest } from "next/server";
import { getProfileSetup } from "@/lib/auth";
import { createSupabaseServerClient } from "@/lib/supabase/server";

function safePath(path: string | null) {
  if (!path || !path.startsWith("/") || path.startsWith("//")) return null;
  if (path.startsWith("/auth/") || path.startsWith("/signin") || path.startsWith("/signup")) return null;
  return path;
}

export async function GET(request: NextRequest) {
  const target = new URL(request.url);
  const supabase = await createSupabaseServerClient();
  if (!supabase) return NextResponse.redirect(new URL("/signin?status=auth-not-configured", request.url));

  const requestedNext = safePath(target.searchParams.get("next"));
  const code = target.searchParams.get("code");
  if (code) {
    const { error } = await supabase.auth.exchangeCodeForSession(code);
    if (error) return NextResponse.redirect(new URL("/signin?status=verification-failed", request.url));
  }

  const { data, error } = await supabase.auth.getUser();
  if (error || !data.user) return NextResponse.redirect(new URL("/signin?status=link-expired", request.url));
  if (requestedNext === "/reset-password") return NextResponse.redirect(new URL("/reset-password", request.url));
  if (requestedNext && requestedNext !== "/onboarding" && requestedNext !== "/dashboard") {
    return NextResponse.redirect(new URL(requestedNext, request.url));
  }

  try {
    const profile = await getProfileSetup(data.user.id);
    if (profile?.onboardingCompleted) return NextResponse.redirect(new URL("/dashboard", request.url));
  } catch {
    // Onboarding will show the database setup error if PostgreSQL is unavailable.
  }
  return NextResponse.redirect(new URL("/onboarding", request.url));
}
