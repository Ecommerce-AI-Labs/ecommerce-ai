import { createClient } from "@/lib/supabase/server";

export const dynamic = "force-dynamic";

export async function GET() {
  try {
    const backendUrl = process.env.BACKEND_API_URL;

    if (!backendUrl) {
      return Response.json(
        { error: "Backend URL is not configured" },
        { status: 500 }
      );
    }

    const supabase = await createClient();

    if (!supabase) {
      return Response.json(
        { error: "Supabase client is unavailable" },
        { status: 500 }
      );
    }

    const {
      data: { session },
      error: sessionError,
    } = await supabase.auth.getSession();

    if (sessionError || !session?.access_token) {
      return Response.json(
        { error: "No authenticated Supabase session found" },
        { status: 401 }
      );
    }

    const response = await fetch(
      `${backendUrl.replace(/\/$/, "")}/auth/me`,
      {
        method: "GET",
        headers: {
          Authorization: `Bearer ${session.access_token}`,
        },
        cache: "no-store",
      }
    );

    const result = await response.json().catch(() => ({
      error: "Backend returned an invalid response",
    }));

    return Response.json(
      {
        authenticated: response.ok,
        backend_status: response.status,
        ...(response.ok ? { user: result } : { error: result }),
      },
      { status: response.ok ? 200 : response.status }
    );
  } catch {
    return Response.json(
      { error: "Could not connect to the backend" },
      { status: 500 }
    );
  }
}
