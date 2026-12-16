import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export async function POST(request: Request) {
  try {
    const body = await request.json();
    const storeId = Number(body.store_id);

    if (!Number.isInteger(storeId) || storeId <= 0) {
      return NextResponse.json(
        { error: "A valid store ID is required." },
        { status: 400 }
      );
    }

    const backendUrl = process.env.BACKEND_API_URL?.replace(/\/$/, "");

    if (!backendUrl) {
      return NextResponse.json(
        { error: "Backend URL is not configured." },
        { status: 500 }
      );
    }

    const supabase = await createClient();

    if (!supabase) {
      return NextResponse.json(
        { error: "Authentication is unavailable." },
        { status: 401 }
      );
    }

    const {
      data: { session },
      error: sessionError,
    } = await supabase.auth.getSession();

    if (sessionError || !session?.access_token) {
      return NextResponse.json(
        { error: "Please sign in again." },
        { status: 401 }
      );
    }

    const response = await fetch(
      `${backendUrl}/sync/shopify/${storeId}`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${session.access_token}`,
          Accept: "application/json",
        },
        cache: "no-store",
      }
    );

    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
      return NextResponse.json(
        {
          error:
            result.detail ??
            result.error ??
            "Shopify sync failed.",
        },
        { status: response.status }
      );
    }

    return NextResponse.json(result);
  } catch {
    return NextResponse.json(
      { error: "Could not start Shopify synchronisation." },
      { status: 500 }
    );
  }
}
