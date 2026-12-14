import { NextResponse, type NextRequest } from "next/server";
import { db } from "@/db";
import { contactInquiries } from "@/db/schema";
import { contactSchema } from "@/lib/contact-schema";
import { isSameOriginRequest } from "@/lib/security";

export const dynamic = "force-dynamic";

const windows = new Map<string, { startedAt: number; count: number }>();
const minute = 60_000;

function underRateLimit(request: NextRequest) {
  const now = Date.now();
  const ip = request.headers.get("x-forwarded-for")?.split(",")[0]?.trim() || "unknown";
  const current = windows.get(ip);
  if (!current || now - current.startedAt > minute) {
    windows.set(ip, { startedAt: now, count: 1 });
    return true;
  }
  if (current.count >= 5) return false;
  current.count += 1;
  return true;
}

export async function POST(request: NextRequest) {
  if (!isSameOriginRequest(request)) return NextResponse.json({ error: "Invalid request origin." }, { status: 403 });
  if (!underRateLimit(request)) return NextResponse.json({ error: "Please wait a minute before trying again." }, { status: 429, headers: { "Retry-After": "60" } });

  let body: unknown;
  try { body = await request.json(); } catch { return NextResponse.json({ error: "The request body must be valid JSON." }, { status: 400 }); }
  const parsed = contactSchema.safeParse(body);
  if (!parsed.success) return NextResponse.json({ error: parsed.error.issues[0]?.message ?? "Check the form details." }, { status: 400 });
  if (parsed.data.website) return NextResponse.json({ error: "This request could not be accepted." }, { status: 400 });

  try {
    const [inquiry] = await db.insert(contactInquiries).values({
      name: parsed.data.name,
      email: parsed.data.email.toLowerCase(),
      company: parsed.data.company || null,
      message: parsed.data.message,
    }).returning({ id: contactInquiries.id });
    return NextResponse.json({ ok: true, reference: inquiry.id }, { status: 201 });
  } catch (error) {
    console.error("contact inquiry insert failed", error);
    return NextResponse.json({ error: "The message could not be sent right now. Please try again later." }, { status: 503 });
  }
}
