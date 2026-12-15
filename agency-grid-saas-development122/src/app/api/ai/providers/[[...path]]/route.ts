import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

async function proxy(request: Request, path: string[]) {
  const base = process.env.AGENCYGRID_BACKEND_URL?.replace(/\/$/, "");
  if (!base) return NextResponse.json({ error: "AI backend is not configured. Set AGENCYGRID_BACKEND_URL on the Next.js server." }, { status: 503 });
  const supabase = await createClient();
  if (!supabase) return NextResponse.json({ error: "Supabase authentication is not configured." }, { status: 503 });
  const { data: { session } } = await supabase.auth.getSession();
  if (!session?.access_token) return NextResponse.json({ error: "Sign in to manage AI providers." }, { status: 401 });
  const url = `${base}/ai/providers${path.length ? `/${path.map(encodeURIComponent).join("/")}` : ""}`;
  const headers = new Headers({ Authorization: `Bearer ${session.access_token}` });
  if (request.method !== "GET") headers.set("Content-Type", "application/json");
  try {
    const upstream = await fetch(url, { method: request.method, headers, body: request.method === "GET" ? undefined : await request.text(), cache: "no-store" });
    const body = await upstream.text();
    return new NextResponse(body, { status: upstream.status, headers: { "Content-Type": upstream.headers.get("content-type") ?? "application/json", "Cache-Control": "no-store" } });
  } catch {
    return NextResponse.json({ error: "Could not reach the AgencyGrid AI backend. Check its URL and availability." }, { status: 502 });
  }
}

export async function GET(request: Request, context: { params: Promise<{ path?: string[] }> }) { return proxy(request, (await context.params).path ?? []); }
export async function PUT(request: Request, context: { params: Promise<{ path?: string[] }> }) { return proxy(request, (await context.params).path ?? []); }
export async function POST(request: Request, context: { params: Promise<{ path?: string[] }> }) { return proxy(request, (await context.params).path ?? []); }
