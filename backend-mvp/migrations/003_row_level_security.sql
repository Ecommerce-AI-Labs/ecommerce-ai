-- Supabase Row Level Security for AgencyGrid.
-- The API server should connect using a trusted server-side PostgreSQL role.
-- Never expose DATABASE_URL or a service-role credential to the browser.

BEGIN;

GRANT USAGE ON SCHEMA public TO authenticated;

CREATE OR REPLACE FUNCTION public.has_business_access(target_business_id integer)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public, auth
AS $$
    SELECT
        EXISTS (
            SELECT 1
            FROM public.business_memberships bm
            WHERE bm.business_id = target_business_id
              AND bm.user_id = auth.uid()::text
        )
        OR EXISTS (
            SELECT 1
            FROM public.agency_clients ac
            WHERE ac.business_id = target_business_id
              AND ac.agency_user_id = auth.uid()::text
              AND ac.approved_at IS NOT NULL
        );
$$;

CREATE OR REPLACE FUNCTION public.has_business_admin_access(target_business_id integer)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public, auth
AS $$
    SELECT EXISTS (
        SELECT 1
        FROM public.business_memberships bm
        WHERE bm.business_id = target_business_id
          AND bm.user_id = auth.uid()::text
          AND bm.role IN ('owner', 'admin')
    );
$$;

CREATE OR REPLACE FUNCTION public.has_business_manager_access(target_business_id integer)
RETURNS boolean
LANGUAGE sql
STABLE
SECURITY DEFINER
SET search_path = pg_catalog, public, auth
AS $$
    SELECT
        EXISTS (
            SELECT 1
            FROM public.business_memberships bm
            WHERE bm.business_id = target_business_id
              AND bm.user_id = auth.uid()::text
              AND bm.role IN ('owner', 'admin', 'manager')
        )
        OR EXISTS (
            SELECT 1
            FROM public.agency_clients ac
            WHERE ac.business_id = target_business_id
              AND ac.agency_user_id = auth.uid()::text
              AND ac.access_level = 'manager'
              AND ac.approved_at IS NOT NULL
        );
$$;

REVOKE ALL ON FUNCTION public.has_business_access(integer) FROM PUBLIC;
REVOKE ALL ON FUNCTION public.has_business_admin_access(integer) FROM PUBLIC;
REVOKE ALL ON FUNCTION public.has_business_manager_access(integer) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION public.has_business_access(integer) TO authenticated;
GRANT EXECUTE ON FUNCTION public.has_business_admin_access(integer) TO authenticated;
GRANT EXECUTE ON FUNCTION public.has_business_manager_access(integer) TO authenticated;

-- Enable RLS on every application table. Tables without an explicit policy are
-- server-only and deny direct access from anon/authenticated API keys.
ALTER TABLE public.businesses ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.business_memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.stores ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.agency_clients ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.integration_connections ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.subscriptions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.notifications ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.reports ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.oauth_states ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.products ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.store_snapshots ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.shopify_products ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.shopify_orders ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.shopify_customers ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.insights ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.recommendations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.trend_analysis ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.ai_messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.analytics_snapshots ENABLE ROW LEVEL SECURITY;

-- Businesses and memberships.
CREATE POLICY businesses_select ON public.businesses
FOR SELECT TO authenticated
USING (public.has_business_access(id) OR created_by = auth.uid()::text);

CREATE POLICY businesses_insert ON public.businesses
FOR INSERT TO authenticated
WITH CHECK (created_by = auth.uid()::text);

CREATE POLICY businesses_update ON public.businesses
FOR UPDATE TO authenticated
USING (public.has_business_admin_access(id))
WITH CHECK (public.has_business_admin_access(id));

CREATE POLICY businesses_delete ON public.businesses
FOR DELETE TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.business_memberships bm
        WHERE bm.business_id = id
          AND bm.user_id = auth.uid()::text
          AND bm.role = 'owner'
    )
);

CREATE POLICY business_memberships_select ON public.business_memberships
FOR SELECT TO authenticated
USING (user_id = auth.uid()::text OR public.has_business_access(business_id));

CREATE POLICY business_memberships_insert ON public.business_memberships
FOR INSERT TO authenticated
WITH CHECK (
    public.has_business_admin_access(business_id)
    OR (
        user_id = auth.uid()::text
        AND EXISTS (
            SELECT 1 FROM public.businesses b
            WHERE b.id = business_id AND b.created_by = auth.uid()::text
        )
    )
);

CREATE POLICY business_memberships_update ON public.business_memberships
FOR UPDATE TO authenticated
USING (public.has_business_admin_access(business_id))
WITH CHECK (public.has_business_admin_access(business_id));

CREATE POLICY business_memberships_delete ON public.business_memberships
FOR DELETE TO authenticated
USING (public.has_business_admin_access(business_id));

-- Stores and approved agency access.
CREATE POLICY agency_clients_select ON public.agency_clients
FOR SELECT TO authenticated
USING (agency_user_id = auth.uid()::text OR public.has_business_access(business_id));

CREATE POLICY agency_clients_manage ON public.agency_clients
FOR ALL TO authenticated
USING (public.has_business_admin_access(business_id))
WITH CHECK (public.has_business_admin_access(business_id));

CREATE POLICY stores_select ON public.stores
FOR SELECT TO authenticated
USING (public.has_business_access(business_id));

CREATE POLICY stores_manage ON public.stores
FOR ALL TO authenticated
USING (public.has_business_manager_access(business_id))
WITH CHECK (public.has_business_manager_access(business_id));

-- Read-only business data. Writes are performed by the trusted API after
-- checking membership permissions and validating the integration connection.
CREATE POLICY reports_select ON public.reports
FOR SELECT TO authenticated
USING (public.has_business_access(business_id));

CREATE POLICY notifications_select ON public.notifications
FOR SELECT TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY notifications_update ON public.notifications
FOR UPDATE TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id))
WITH CHECK (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY audit_logs_select ON public.audit_logs
FOR SELECT TO authenticated
USING (business_id IS NOT NULL AND public.has_business_admin_access(business_id));

CREATE POLICY shopify_products_select ON public.shopify_products
FOR SELECT TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.stores s
        WHERE s.id = store_id AND public.has_business_access(s.business_id)
    )
);

CREATE POLICY shopify_orders_select ON public.shopify_orders
FOR SELECT TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.stores s
        WHERE s.id = store_id AND public.has_business_access(s.business_id)
    )
);

CREATE POLICY shopify_customers_select ON public.shopify_customers
FOR SELECT TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.stores s
        WHERE s.id = store_id AND public.has_business_access(s.business_id)
    )
);

CREATE POLICY store_snapshots_select ON public.store_snapshots
FOR SELECT TO authenticated
USING (
    store_id IS NOT NULL AND EXISTS (
        SELECT 1 FROM public.stores s
        WHERE s.id = store_id AND public.has_business_access(s.business_id)
    )
);

CREATE POLICY analytics_snapshots_select ON public.analytics_snapshots
FOR SELECT TO authenticated
USING (
    EXISTS (
        SELECT 1 FROM public.stores s
        WHERE s.id = store_id AND public.has_business_access(s.business_id)
    )
);

-- AI memory is private to the user who created the conversation and the
-- business members who have access to the related business.
CREATE POLICY ai_conversations_select ON public.ai_conversations
FOR SELECT TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY ai_conversations_insert ON public.ai_conversations
FOR INSERT TO authenticated
WITH CHECK (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY ai_conversations_update ON public.ai_conversations
FOR UPDATE TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id))
WITH CHECK (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY ai_conversations_delete ON public.ai_conversations
FOR DELETE TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY ai_messages_select ON public.ai_messages
FOR SELECT TO authenticated
USING (user_id = auth.uid()::text AND public.has_business_access(business_id));

CREATE POLICY ai_messages_insert ON public.ai_messages
FOR INSERT TO authenticated
WITH CHECK (user_id = auth.uid()::text AND public.has_business_access(business_id));

-- Grant only the table privileges that the browser may use under RLS.
GRANT SELECT, INSERT, UPDATE, DELETE ON public.businesses TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.business_memberships TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.stores TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.agency_clients TO authenticated;
GRANT SELECT ON public.shopify_products TO authenticated;
GRANT SELECT ON public.shopify_orders TO authenticated;
GRANT SELECT ON public.shopify_customers TO authenticated;
GRANT SELECT ON public.store_snapshots TO authenticated;
GRANT SELECT ON public.analytics_snapshots TO authenticated;
GRANT SELECT ON public.reports TO authenticated;
GRANT SELECT, INSERT, UPDATE, DELETE ON public.ai_conversations TO authenticated;
GRANT SELECT, INSERT ON public.ai_messages TO authenticated;
GRANT SELECT, UPDATE ON public.notifications TO authenticated;
GRANT SELECT ON public.audit_logs TO authenticated;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO authenticated;

COMMIT;
