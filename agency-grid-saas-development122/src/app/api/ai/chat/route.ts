import { NextResponse } from "next/server";

function createAnswer(message: string) {
  const query = message.toLowerCase();
  if (query.includes("stock") || query.includes("restock") || query.includes("inventory")) {
    return "Everyday Tote is moving 2.4× faster than its weekly average and has about 6 days of cover. Replenishing before Friday is the safest next move; Canvas Weekender is stable for now.";
  }
  if (query.includes("profit") || query.includes("margin")) {
    return "Net profit is up 8.4% this period. Higher repeat-customer orders are helping offset a small increase in paid acquisition costs. Protecting the top two product margins is the clearest opportunity.";
  }
  if (query.includes("customer") || query.includes("repeat") || query.includes("retention")) {
    return "Returning customers contributed 34% of this week’s orders, up 5 points from the previous period. The Weekend Essentials collection is bringing the strongest repeat rate.";
  }
  return "Revenue is pacing 12.8% ahead of last week, with the strongest lift from returning customers. Your best next move is to keep the Everyday Tote in stock and build on the campaign that brought those customers back.";
}

export async function POST(request: Request) {
  const body = await request.json().catch(() => ({})) as { message?: string };
  const message = body.message?.trim();
  if (!message) return NextResponse.json({ error: "Add a question to continue." }, { status: 400 });
  return NextResponse.json({ answer: createAnswer(message), mode: "preview" });
}
