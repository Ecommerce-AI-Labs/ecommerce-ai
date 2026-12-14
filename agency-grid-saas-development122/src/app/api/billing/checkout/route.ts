import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";
import { plans } from "@/lib/data";

export async function POST(request: Request) {
  const body = await request.json().catch(() => ({})) as { planKey?: string; interval?: string };
  const plan = plans.find((item) => item.key === body.planKey);
  if (!plan) return NextResponse.json({ error: "Choose a valid plan." }, { status: 400 });
  const supabase = await createClient();
  if (supabase) {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return NextResponse.json({ error: "Sign in to continue." }, { status: 401 });
  }
  return NextResponse.json({
    ok: true,
    status: "stub",
    message: "Stripe checkout will be enabled when billing credentials are connected.",
    checkoutUrl: `/dashboard/billing?plan=${plan.key}&checkout=preview`,
    plan: plan.key,
    interval: body.interval === "yearly" ? "yearly" : "monthly",
  });
}
