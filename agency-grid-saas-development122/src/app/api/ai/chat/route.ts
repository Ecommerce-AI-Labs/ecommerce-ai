import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export async function POST(request: Request) {
  const base = process.env.AGENCYGRID_BACKEND_URL?.replace(/\/$/, "");
  if (!base) return NextResponse.json({ error: "AI backend is not configured on the server." }, { status: 503 });
  const supabase = await createClient();
  if (!supabase) return NextResponse.json({ error: "Supabase authentication is not configured." }, { status: 503 });
  const { data: { session } } = await supabase.auth.getSession();
  if (!session?.access_token) return NextResponse.json({ error: "Sign in to use the AgencyGrid assistant." }, { status: 401 });
  let body: unknown;
  try { body = await request.json(); }
  catch { return NextResponse.json({ error: "Request body must be valid JSON." }, { status: 400 }); }
  try {
    const upstream = await fetch(`${base}/ai/providers/chat`, { method: "POST", headers: { Authorization: `Bearer ${session.access_token}`, "Content-Type": "application/json" }, body: JSON.stringify(body), cache: "no-store" });
    const responseBody = await upstream.text();
    return new NextResponse(responseBody, { status: upstream.status, headers: { "Content-Type": upstream.headers.get("content-type") ?? "application/json", "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ error: "Could not reach the AgencyGrid AI backend." }, { status: 502 });
  }
}
