import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export const runtime = "nodejs";

type ChatRequest = {
  message?: string;
  conversation_id?: number | null;
};

export async function POST(request: Request) {
  try {
    const body = (await request.json().catch(() => null)) as ChatRequest | null;
    const message = body?.message?.trim();
    const conversationId = body?.conversation_id;

    if (!message || message.length > 8000) {
      return NextResponse.json(
        { error: "Enter a message of up to 8,000 characters." },
        { status: 400 }
      );
    }

    if (
      conversationId !== undefined &&
      conversationId !== null &&
      (!Number.isInteger(conversationId) || conversationId <= 0)
    ) {
      return NextResponse.json(
        { error: "Invalid conversation ID." },
        { status: 400 }
      );
    }

    const backendUrl = process.env.BACKEND_API_URL?.replace(/\/+$/, "");

    if (!backendUrl) {
      return NextResponse.json(
        { error: "The AI backend is not configured." },
        { status: 503 }
      );
    }

    const supabase = await createClient();

    if (!supabase) {
      return NextResponse.json(
        { error: "Authentication service is unavailable." },
        { status: 503 }
      );
    }
    const {
      data: { session },
      error: sessionError,
    } = await supabase.auth.getSession();

    if (sessionError || !session?.access_token) {
      return NextResponse.json(
        { error: "You must be signed in to use the AI assistant." },
        { status: 401 }
      );
    }

    const headers = {
      Authorization: `Bearer ${session.access_token}`,
      Accept: "application/json",
    };

    const businessesResponse = await fetch(`${backendUrl}/businesses`, {
      method: "GET",
      headers,
      cache: "no-store",
      signal: AbortSignal.timeout(15000),
    });

    if (!businessesResponse.ok) {
      return NextResponse.json(
        { error: "Could not retrieve your business access." },
        { status: businessesResponse.status === 401 ? 401 : 502 }
      );
    }

    const businessesPayload = await businessesResponse.json();
    const businesses = Array.isArray(businessesPayload)
      ? businessesPayload
      : businessesPayload?.businesses;

    if (!Array.isArray(businesses) || businesses.length === 0) {
      return NextResponse.json(
        { error: "No business is linked to this account yet." },
        { status: 409 }
      );
    }

    if (businesses.length !== 1) {
      return NextResponse.json(
        {
          error: "Business selection is required before using the assistant.",
          code: "BUSINESS_SELECTION_REQUIRED",
        },
        { status: 409 }
      );
    }

    const businessId = businesses[0]?.id;

    if (!Number.isInteger(businessId) || businessId <= 0) {
      return NextResponse.json(
        { error: "The business record returned an invalid ID." },
        { status: 502 }
      );
    }

    const aiResponse = await fetch(`${backendUrl}/ai/ask`, {
      method: "POST",
      headers: {
        ...headers,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        business_id: businessId,
        question: message,
        ...(conversationId ? { conversation_id: conversationId } : {}),
      }),
      cache: "no-store",
      signal: AbortSignal.timeout(60000),
    });

    const responseData = await aiResponse.json().catch(() => null);

    if (!aiResponse.ok) {
      return NextResponse.json(
        {
          error:
            responseData?.detail ||
            responseData?.error ||
            "The AI backend could not process your question.",
        },
        { status: aiResponse.status }
      );
    }

    return NextResponse.json(responseData);
  } catch (error) {
    if (error instanceof Error && error.name === "TimeoutError") {
      return NextResponse.json(
        { error: "The AI request timed out. Please try again." },
        { status: 504 }
      );
    }

    console.error("AI chat proxy error:", error);

    return NextResponse.json(
      { error: "An unexpected error occurred while contacting the AI service." },
      { status: 500 }
    );
  }
}
