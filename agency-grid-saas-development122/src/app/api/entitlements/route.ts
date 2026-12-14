import { NextResponse } from "next/server";
import { getEntitlementsForUser } from "@/lib/entitlements";
import { createClient } from "@/lib/supabase/server";

export async function GET() {
  const supabase = await createClient();
  if (!supabase) return NextResponse.json(await getEntitlementsForUser());
  const { data: { user } } = await supabase.auth.getUser();
  return NextResponse.json(await getEntitlementsForUser(user?.id));
}
