
import { NextResponse } from "next/server";
import { createClient } from "@/lib/supabase/server";

export async function POST(request: Request) {
  try {
    const body = await request.json();

    const storeId = Number(body.store_id);
    const shopDomain = String(body.credentials?.shop_domain ?? "").trim();
    const accessToken = String(body.credentials?.access_token ?? "").trim();

    if (
      !Number.isInteger(storeId) ||
      storeId <= 0 ||
      !shopDomain ||
      !accessToken
    ) {
      return NextResponse.json(
        { error: "A valid store, Shopify domain and access token are required." },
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
      `${backendUrl}/integrations/connections`,
      {
        method: "POST",
        headers: {
          Authorization: `Bearer ${session.access_token}`,
          "Content-Type": "application/json",
          Accept: "application/json",
        },
        body: JSON.stringify({
          store_id: storeId,
          provider: "shopify",
          credentials: {
            shop_domain: shopDomain,
            access_token: accessToken,
          },
          scopes: [],
        }),
        cache: "no-store",
      }
    );

    const result = await response.json().catch(() => ({}));

    if (!response.ok) {
      return NextResponse.json(
        { error: result.detail ?? result.error ?? "Could not save Shopify connection." },
        { status: response.status }
      );
    }

    return NextResponse.json(result, { status: response.status });
  } catch {
    return NextResponse.json(
      { error: "Could not process the Shopify connection." },
      { status: 500 }
    );
  }
}
