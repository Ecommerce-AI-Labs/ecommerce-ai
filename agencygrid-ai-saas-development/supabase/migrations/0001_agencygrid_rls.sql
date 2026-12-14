-- Run after `npx drizzle-kit push` against the existing Supabase project.
-- Never disable RLS in order to make an application query work.

create or replace function public.agencygrid_can_access_workspace(target_workspace uuid)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.workspace_members member
    where member.workspace_id = target_workspace
      and member.profile_id = auth.uid()
      and member.status = 'active'
  ) or exists (
    select 1
    from public.agency_clients link
    join public.workspace_members member
      on member.workspace_id = link.agency_workspace_id
    where link.client_workspace_id = target_workspace
      and link.archived_at is null
      and member.profile_id = auth.uid()
      and member.status = 'active'
  );
$$;

create or replace function public.agencygrid_has_workspace_role(
  target_workspace uuid,
  allowed_roles text[]
)
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1
    from public.workspace_members member
    where member.workspace_id = target_workspace
      and member.profile_id = auth.uid()
      and member.status = 'active'
      and member.role::text = any(allowed_roles)
  );
$$;

alter table public.profiles enable row level security;
alter table public.workspaces enable row level security;
alter table public.workspace_members enable row level security;
alter table public.agency_clients enable row level security;
alter table public.products enable row level security;
alter table public.inventory_movements enable row level security;
alter table public.orders enable row level security;
alter table public.order_items enable row level security;
alter table public.financial_transactions enable row level security;
alter table public.integration_connections enable row level security;
alter table public.ai_conversations enable row level security;
alter table public.ai_messages enable row level security;
alter table public.notifications enable row level security;
alter table public.subscriptions enable row level security;
alter table public.contact_inquiries enable row level security;
-- Intentionally no anon/authenticated policy on contact_inquiries: only the server inserts or reads it.

-- Users may only inspect or update their own profile.
create policy "profiles_select_self" on public.profiles
  for select using (id = (select auth.uid()));
create policy "profiles_update_self" on public.profiles
  for update using (id = (select auth.uid()))
  with check (id = (select auth.uid()));

create policy "workspaces_select_members" on public.workspaces
  for select using (public.agencygrid_can_access_workspace(id));
create policy "workspaces_insert_owner" on public.workspaces
  for insert with check (owner_id = (select auth.uid()));
create policy "workspaces_update_admin" on public.workspaces
  for update using (public.agencygrid_has_workspace_role(id, array['owner', 'admin']))
  with check (public.agencygrid_has_workspace_role(id, array['owner', 'admin']));

create policy "workspace_members_select_authorized" on public.workspace_members
  for select using (
    profile_id = (select auth.uid())
    or public.agencygrid_can_access_workspace(workspace_id)
  );
create policy "workspace_members_insert_admin" on public.workspace_members
  for insert with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));
create policy "workspace_members_update_admin" on public.workspace_members
  for update using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']))
  with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));
create policy "workspace_members_delete_admin" on public.workspace_members
  for delete using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));

create policy "agency_clients_select_linked" on public.agency_clients
  for select using (
    public.agencygrid_can_access_workspace(agency_workspace_id)
    or public.agencygrid_can_access_workspace(client_workspace_id)
  );
create policy "agency_clients_insert_agency_admin" on public.agency_clients
  for insert with check (
    public.agencygrid_has_workspace_role(agency_workspace_id, array['owner', 'admin'])
    and exists (
      select 1 from public.workspaces agency
      where agency.id = agency_workspace_id and agency.type = 'agency'
    )
  );
create policy "agency_clients_update_agency_admin" on public.agency_clients
  for update using (public.agencygrid_has_workspace_role(agency_workspace_id, array['owner', 'admin']))
  with check (public.agencygrid_has_workspace_role(agency_workspace_id, array['owner', 'admin']));

create policy "products_select_workspace" on public.products
  for select using (public.agencygrid_can_access_workspace(workspace_id));
create policy "products_insert_editor" on public.products
  for insert with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin', 'member']));
create policy "products_update_editor" on public.products
  for update using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin', 'member']))
  with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin', 'member']));
create policy "products_delete_admin" on public.products
  for delete using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));

create policy "inventory_movements_select_workspace" on public.inventory_movements
  for select using (public.agencygrid_can_access_workspace(workspace_id));
create policy "inventory_movements_insert_editor" on public.inventory_movements
  for insert with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin', 'member']));

create policy "orders_select_workspace" on public.orders
  for select using (public.agencygrid_can_access_workspace(workspace_id));
create policy "orders_insert_admin" on public.orders
  for insert with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));
create policy "order_items_select_workspace" on public.order_items
  for select using (
    exists (
      select 1 from public.orders order_row
      where order_row.id = order_id
        and public.agencygrid_can_access_workspace(order_row.workspace_id)
    )
  );
create policy "order_items_insert_admin" on public.order_items
  for insert with check (
    exists (
      select 1 from public.orders order_row
      where order_row.id = order_id
        and public.agencygrid_has_workspace_role(order_row.workspace_id, array['owner', 'admin'])
    )
  );

create policy "financial_transactions_select_workspace" on public.financial_transactions
  for select using (public.agencygrid_can_access_workspace(workspace_id));
create policy "financial_transactions_insert_admin" on public.financial_transactions
  for insert with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));
create policy "financial_transactions_update_admin" on public.financial_transactions
  for update using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']))
  with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));
create policy "financial_transactions_delete_admin" on public.financial_transactions
  for delete using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));

create policy "integrations_select_workspace" on public.integration_connections
  for select using (public.agencygrid_can_access_workspace(workspace_id));
create policy "integrations_manage_admin" on public.integration_connections
  for all using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']))
  with check (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));

create policy "ai_conversations_select_owner" on public.ai_conversations
  for select using (
    created_by = (select auth.uid())
    and public.agencygrid_can_access_workspace(workspace_id)
  );
create policy "ai_conversations_insert_member" on public.ai_conversations
  for insert with check (
    created_by = (select auth.uid())
    and public.agencygrid_can_access_workspace(workspace_id)
  );
create policy "ai_conversations_update_owner" on public.ai_conversations
  for update using (created_by = (select auth.uid()))
  with check (created_by = (select auth.uid()));
create policy "ai_messages_select_conversation_owner" on public.ai_messages
  for select using (
    exists (
      select 1 from public.ai_conversations conversation
      where conversation.id = conversation_id
        and conversation.created_by = (select auth.uid())
        and public.agencygrid_can_access_workspace(conversation.workspace_id)
    )
  );
create policy "ai_messages_insert_conversation_owner" on public.ai_messages
  for insert with check (
    exists (
      select 1 from public.ai_conversations conversation
      where conversation.id = conversation_id
        and conversation.created_by = (select auth.uid())
        and public.agencygrid_can_access_workspace(conversation.workspace_id)
    )
  );

create policy "notifications_select_self" on public.notifications
  for select using (
    profile_id = (select auth.uid())
    and (workspace_id is null or public.agencygrid_can_access_workspace(workspace_id))
  );
create policy "notifications_update_self" on public.notifications
  for update using (profile_id = (select auth.uid()))
  with check (profile_id = (select auth.uid()));

create policy "subscriptions_select_workspace_admin" on public.subscriptions
  for select using (public.agencygrid_has_workspace_role(workspace_id, array['owner', 'admin']));

-- Keep profiles synchronized with Supabase Auth. This trigger creates no workspace;
-- the authenticated user must explicitly finish onboarding first.
create or replace function public.agencygrid_handle_new_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
declare
  requested_account_type text;
begin
  requested_account_type := coalesce(new.raw_user_meta_data ->> 'account_type', 'business');
  if requested_account_type not in ('business', 'agency') then
    requested_account_type := 'business';
  end if;

  insert into public.profiles (id, email, full_name, account_type)
  values (
    new.id,
    coalesce(new.email, ''),
    coalesce(nullif(new.raw_user_meta_data ->> 'full_name', ''), 'New user'),
    requested_account_type::public.account_type
  )
  on conflict (id) do update
    set email = excluded.email,
        full_name = case when public.profiles.full_name = 'New user' then excluded.full_name else public.profiles.full_name end,
        updated_at = now();
  return new;
end;
$$;

drop trigger if exists on_auth_user_created_agencygrid on auth.users;
create trigger on_auth_user_created_agencygrid
after insert on auth.users
for each row execute procedure public.agencygrid_handle_new_user();
