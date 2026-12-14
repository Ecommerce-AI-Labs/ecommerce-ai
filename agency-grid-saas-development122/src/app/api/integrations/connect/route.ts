import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { integrations } from "@/lib/data";

export async function POST(request: Request) {
  const body = await request.json().catch(() => ({})) as { provider?: string };
  const integration = integrations.find((item) => item.name.toLowerCase() === body.provider?.toLowerCase());
  if (!integration) return NextResponse.json({ error: "Unknown integration." }, { status: 404 });
  if (integration.status === "coming_soon") return NextResponse.json({ ok: true, status: "coming_soon" });
  const supabase = await createClient();
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return NextResponse.json({ error: "Sign in to connect an integration." }, { status: 401 });
    // OAuth provider configuration can be added here without changing the integration UI.
  }
  return NextResponse.json({ ok: true, status: "pending", provider: integration.name, message: "Connection setup is ready for OAuth credentials." });
}
