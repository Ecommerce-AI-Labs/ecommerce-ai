import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

async function proxy(request: Request, context: { params: Promise<{ path: string[] }> }) {
  const base = process.env.AGENCYGRID_BACKEND_URL?.replace(/\/$/, "");
  if (!base) return NextResponse.json({ error: "Backend URL is not configured." }, { status: 503 });
  const supabase = await createClient();
  if (!supabase) return NextResponse.json({ error: "Supabase is not configured." }, { status: 503 });
  const { data: { session } } = await supabase.auth.getSession();
  if (!session?.access_token) return NextResponse.json({ error: "Sign in required." }, { status: 401 });
  const { path } = await context.params;
  const query = new URL(request.url).search;
  const url = `${base}/${path.map(encodeURIComponent).join("/")}${query}`;
  try {
    const incoming = new Headers();
    incoming.set("Authorization", `Bearer ${session.access_token}`);
    const contentType = request.headers.get("content-type");
    const fileUpload = request.method === "PUT" && path.includes("file");
    if (contentType && request.method !== "GET" && request.method !== "DELETE") incoming.set("Content-Type", contentType);
    const fileName = request.headers.get("x-file-name");
    if (fileName && fileUpload) incoming.set("x-file-name", fileName);
    const upstream = await fetch(url, { method: request.method, headers: incoming, body: ["GET", "DELETE"].includes(request.method) ? undefined : await request.arrayBuffer(), cache: "no-store" });
    const headers = new Headers({ "Cache-Control": "no-store" });
    const responseType = upstream.headers.get("content-type");
    const disposition = upstream.headers.get("content-disposition");
    if (responseType) headers.set("Content-Type", responseType);
    if (disposition) headers.set("Content-Disposition", disposition);
    return new NextResponse(await upstream.arrayBuffer(), { status: upstream.status, headers });
  } catch { return NextResponse.json({ error: "Could not reach AgencyGrid backend." }, { status: 502 }); }
}
export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const PATCH = proxy;
export const DELETE = proxy;
