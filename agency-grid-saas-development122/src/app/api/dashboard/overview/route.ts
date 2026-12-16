
import { cookies } from "next/headers";
import { createClient } from "@/lib/supabase/server";
import { getDashboardOverview } from "@/lib/data";

export const dynamic = "force-dynamic";

type ApiObject = Record<string, unknown>;

function getArray(payload: unknown, key: string): ApiObject[] {
  if (Array.isArray(payload)) return payload as ApiObject[];

  if (
    payload &&
    typeof payload === "object" &&
    Array.isArray((payload as ApiObject)[key])
  ) {
    return (payload as ApiObject)[key] as ApiObject[];
  }

  return [];
}

async function backendGet(url: string, token: string) {
  return fetch(url, {
    method: "GET",
    headers: {
      Authorization: `Bearer ${token}`,
      Accept: "application/json",
    },
    cache: "no-store",
  });
}

export async function GET() {
  try {
    const cookieStore = await cookies();
    const demoCookie = cookieStore.get("agency_grid_demo")?.value;

    if (demoCookie === "1") {
      const data = await getDashboardOverview();

      return Response.json({
        mode: "demo",
        status: "ready",
        storeName: "Northstar Supply",
        data,
      });
    }

    const backendUrl = process.env.BACKEND_API_URL?.replace(/\/$/, "");

    if (!backendUrl) {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Backend URL is not configured.",
        },
        { status: 500 }
      );
    }

    const supabase = await createClient();

    if (!supabase) {
      return Response.json(
        { mode: "live", status: "unauthenticated" },
        { status: 401 }
      );
    }

    const {
      data: { session },
      error: sessionError,
    } = await supabase.auth.getSession();

    if (sessionError || !session?.access_token) {
      return Response.json(
        { mode: "live", status: "unauthenticated" },
        { status: 401 }
      );
    }

    const token = session.access_token;

    const businessesResponse = await backendGet(
      `${backendUrl}/businesses`,
      token
    );

    if (!businessesResponse.ok) {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Could not retrieve your businesses.",
          backend_status: businessesResponse.status,
        },
        { status: businessesResponse.status }
      );
    }

    const businessesPayload = await businessesResponse.json();
    const businesses = getArray(businessesPayload, "businesses");

    if (businesses.length === 0) {
      return Response.json({
        mode: "live",
        status: "no_business",
        data: null,
      });
    }

    if (businesses.length > 1) {
      return Response.json({
        mode: "live",
        status: "workspace_selection_required",
        businesses: businesses.map((business) => ({
          id: business.id,
          name: business.name,
        })),
        data: null,
      });
    }

    const business = businesses[0];

    if (typeof business.id !== "number") {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Invalid business response.",
        },
        { status: 502 }
      );
    }

    const storesResponse = await backendGet(
      `${backendUrl}/businesses/${business.id}/stores`,
      token
    );

    if (!storesResponse.ok) {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Could not retrieve your stores.",
          backend_status: storesResponse.status,
        },
        { status: storesResponse.status }
      );
    }

    const storesPayload = await storesResponse.json();
    const stores = getArray(storesPayload, "stores");

    if (stores.length === 0) {
      return Response.json({
        mode: "live",
        status: "no_store",
        business: {
          id: business.id,
          name: business.name,
          currency: business.currency,
        },
        data: null,
      });
    }

    if (stores.length > 1) {
      return Response.json({
        mode: "live",
        status: "store_selection_required",
        business: {
          id: business.id,
          name: business.name,
          currency: business.currency,
        },
        stores: stores.map((store) => ({
          id: store.id,
          name: store.name,
          platform: store.platform,
        })),
        data: null,
      });
    }

    const store = stores[0];

    if (typeof store.id !== "number") {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Invalid store response.",
        },
        { status: 502 }
      );
    }

    const dashboardResponse = await backendGet(
      `${backendUrl}/dashboard/overview/${store.id}`,
      token
    );

    if (!dashboardResponse.ok) {
      return Response.json(
        {
          mode: "live",
          status: "error",
          error: "Could not retrieve dashboard data.",
          backend_status: dashboardResponse.status,
        },
        { status: dashboardResponse.status }
      );
    }

    const dashboard = await dashboardResponse.json();

    // Shopify connection status is fetched separately.
    // Failure here must not prevent the dashboard from loading.
    let shopify = {
      status: "unknown",
      configured: false,
      connected: false,
      syncing: false,
      last_synced_at: null as string | null,
      last_error: null as string | null,
    };

    try {
      const integrationsResponse = await backendGet(
        `${backendUrl}/integrations/connections/${store.id}`,
        token
      );

      if (integrationsResponse.ok) {
        const integrationsPayload = await integrationsResponse.json();
        const connections = getArray(
          integrationsPayload,
          "connections"
        );

        const connection = connections.find(
          (item) =>
            typeof item.provider === "string" &&
            item.provider.toLowerCase() === "shopify"
        );

        if (connection) {
          const connectionStatus =
            typeof connection.status === "string"
              ? connection.status
              : "unknown";

          shopify = {
            status: connectionStatus,
            configured: true,
            connected: connectionStatus === "connected",
            syncing: connectionStatus === "syncing",
            last_synced_at:
              typeof connection.last_synced_at === "string"
                ? connection.last_synced_at
                : null,
            last_error:
              typeof connection.last_error === "string"
                ? connection.last_error
                : null,
          };
        } else {
          shopify.status = "not_connected";
        }
      }
    } catch {
      // Keep integration status unknown if the request fails.
    }

    return Response.json({
      mode: "live",
      status: dashboard.status,
      storeName: dashboard.store?.name ?? store.name,
store: {
  id: store.id,
  name: store.name,
  platform: store.platform,
},
business: {
        id: business.id,
        name: business.name,
        currency: business.currency,
      },
      shopify,
      data: dashboard,
    });
  } catch {
    return Response.json(
      {
        mode: "live",
        status: "error",
        error: "The dashboard could not be loaded.",
      },
      { status: 500 }
    );
  }
}
