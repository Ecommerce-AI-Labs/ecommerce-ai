import { NextResponse } from "next/server";
import { getFeatureCatalog, getPlanCatalog, savePlanCatalog } from "@/lib/data/server";
import { createClient } from "@/lib/supabase/server";
import type { Plan } from "@/lib/data";

async function ensureAdmin() {
  const supabase = await createClient();
  if (!supabase) return { supabase: null, allowed: true };
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return { supabase, allowed: false };
  const { data: profile } = await supabase.from("profiles").select("role").eq("id", user.id).maybeSingle();
  return { supabase, allowed: profile?.role === "admin" };
}

export async function GET() {
  const { allowed } = await ensureAdmin();
  if (!allowed) return NextResponse.json({ error: "Admin access required." }, { status: 403 });
  const [plans, features] = await Promise.all([getPlanCatalog(), getFeatureCatalog()]);
  return NextResponse.json({ plans, features });
}

export async function PUT(request: Request) {
  const { allowed } = await ensureAdmin();
  if (!allowed) return NextResponse.json({ error: "Admin access required." }, { status: 403 });
  try {
    const payload = await request.json() as { plans?: Plan[] };
    if (!Array.isArray(payload.plans) || payload.plans.length !== 3) {
      return NextResponse.json({ error: "Send all three plan records." }, { status: 400 });
    }
    const result = await savePlanCatalog(payload.plans);
    return NextResponse.json(result);
  } catch (error) {
    return NextResponse.json({ error: error instanceof Error ? error.message : "Unable to save plan changes." }, { status: 500 });
  }
}
