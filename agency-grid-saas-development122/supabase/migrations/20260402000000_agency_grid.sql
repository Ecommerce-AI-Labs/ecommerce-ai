-- Agency Grid: core plans, entitlements, profiles and store connections.
-- Apply this migration in the Supabase SQL editor or with Supabase CLI.

create extension if not exists pgcrypto;

create table if not exists public.profiles (
  id uuid primary key references auth.users(id) on delete cascade,
  email text not null,
  full_name text,
  role text not null default 'user' check (role in ('user', 'admin')),
  created_at timestamptz not null default now()
);

create table if not exists public.plans (
  id uuid primary key default gen_random_uuid(),
  key text not null unique,
  name text not null,
  price_monthly numeric(10,2) not null default 0 check (price_monthly >= 0),
  price_yearly numeric(10,2) not null default 0 check (price_yearly >= 0),
  is_popular boolean not null default false,
  sort_order integer not null default 0,
  created_at timestamptz not null default now()
);

create table if not exists public.features (
  id uuid primary key default gen_random_uuid(),
  key text not null unique,
  name text not null,
  description text not null default '',
  category text not null check (category in ('Analytics', 'AI', 'Operations', 'Advanced')),
  status text not null default 'live' check (status in ('live', 'coming_soon')),
  created_at timestamptz not null default now()
);

create table if not exists public.plan_features (
  plan_id uuid not null references public.plans(id) on delete cascade,
  feature_id uuid not null references public.features(id) on delete cascade,
  primary key (plan_id, feature_id)
);

create table if not exists public.plan_limits (
  plan_id uuid not null references public.plans(id) on delete cascade,
  limit_key text not null,
  value integer not null,
  primary key (plan_id, limit_key)
);

create table if not exists public.subscriptions (
  user_id uuid primary key references public.profiles(id) on delete cascade,
  plan_id uuid not null references public.plans(id),
  status text not null default 'active' check (status in ('active', 'trialing', 'past_due', 'canceled')),
  current_period_end timestamptz,
  stripe_customer_id text,
  created_at timestamptz not null default now()
);

create table if not exists public.stores (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  name text not null,
  platform text not null default 'shopify',
  created_at timestamptz not null default now()
);

create table if not exists public.user_integrations (
  id uuid primary key default gen_random_uuid(),
  user_id uuid not null references public.profiles(id) on delete cascade,
  provider text not null,
  status text not null default 'pending' check (status in ('pending', 'connected', 'error', 'disconnected')),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now(),
  unique (user_id, provider)
);

create index if not exists stores_user_id_idx on public.stores(user_id);
create index if not exists subscriptions_plan_id_idx on public.subscriptions(plan_id);
create index if not exists user_integrations_user_id_idx on public.user_integrations(user_id);

-- Admin checks use SECURITY DEFINER so the profile RLS policy does not recurse.
create or replace function public.is_agency_grid_admin()
returns boolean
language sql
stable
security definer
set search_path = public
as $$
  select exists (
    select 1 from public.profiles
    where id = auth.uid() and role = 'admin'
  );
$$;

create or replace function public.handle_new_agency_grid_user()
returns trigger
language plpgsql
security definer
set search_path = public
as $$
begin
  insert into public.profiles (id, email, full_name, role)
  values (
    new.id,
    coalesce(new.email, ''),
    nullif(new.raw_user_meta_data ->> 'full_name', ''),
    'user'
  )
  on conflict (id) do update set email = excluded.email;

  insert into public.subscriptions (user_id, plan_id, status)
  select new.id, id, 'active'
  from public.plans
  where key = 'starter'
  on conflict (user_id) do nothing;

  return new;
end;
$$;

drop trigger if exists on_auth_user_created_agency_grid on auth.users;
create trigger on_auth_user_created_agency_grid
after insert on auth.users
for each row execute procedure public.handle_new_agency_grid_user();

alter table public.profiles enable row level security;
alter table public.plans enable row level security;
alter table public.features enable row level security;
alter table public.plan_features enable row level security;
alter table public.plan_limits enable row level security;
alter table public.subscriptions enable row level security;
alter table public.stores enable row level security;
alter table public.user_integrations enable row level security;

-- Profiles: users can see and edit themselves; admins can manage workspace profiles.
drop policy if exists "Users read own profile" on public.profiles;
create policy "Users read own profile" on public.profiles for select to authenticated
using (auth.uid() = id or public.is_agency_grid_admin());
drop policy if exists "Users update own profile" on public.profiles;
create policy "Users update own profile" on public.profiles for update to authenticated
using (auth.uid() = id or public.is_agency_grid_admin())
with check (auth.uid() = id or public.is_agency_grid_admin());
drop policy if exists "Admins manage profiles" on public.profiles;
create policy "Admins manage profiles" on public.profiles for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

-- Plan catalog and feature mapping is readable for public pricing and signed-in gates.
drop policy if exists "Plans are readable" on public.plans;
create policy "Plans are readable" on public.plans for select to anon, authenticated using (true);
drop policy if exists "Admins manage plans" on public.plans;
create policy "Admins manage plans" on public.plans for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

drop policy if exists "Features are readable" on public.features;
create policy "Features are readable" on public.features for select to anon, authenticated using (true);
drop policy if exists "Admins manage features" on public.features;
create policy "Admins manage features" on public.features for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

drop policy if exists "Plan feature mappings are readable" on public.plan_features;
create policy "Plan feature mappings are readable" on public.plan_features for select to anon, authenticated using (true);
drop policy if exists "Admins manage plan feature mappings" on public.plan_features;
create policy "Admins manage plan feature mappings" on public.plan_features for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

drop policy if exists "Plan limits are readable" on public.plan_limits;
create policy "Plan limits are readable" on public.plan_limits for select to anon, authenticated using (true);
drop policy if exists "Admins manage plan limits" on public.plan_limits;
create policy "Admins manage plan limits" on public.plan_limits for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

-- Subscription details are private to the account owner and admins.
drop policy if exists "Users read own subscription" on public.subscriptions;
create policy "Users read own subscription" on public.subscriptions for select to authenticated
using (auth.uid() = user_id or public.is_agency_grid_admin());
drop policy if exists "Admins manage subscriptions" on public.subscriptions;
create policy "Admins manage subscriptions" on public.subscriptions for all to authenticated
using (public.is_agency_grid_admin()) with check (public.is_agency_grid_admin());

-- Store and integration rows are always scoped to the signed-in user.
drop policy if exists "Users manage own stores" on public.stores;
create policy "Users manage own stores" on public.stores for all to authenticated
using (auth.uid() = user_id or public.is_agency_grid_admin())
with check (auth.uid() = user_id or public.is_agency_grid_admin());
drop policy if exists "Users manage own integrations" on public.user_integrations;
create policy "Users manage own integrations" on public.user_integrations for all to authenticated
using (auth.uid() = user_id or public.is_agency_grid_admin())
with check (auth.uid() = user_id or public.is_agency_grid_admin());

-- Public/anonymous users never need write grants; all writes are behind RLS.
grant select on public.plans, public.features, public.plan_features, public.plan_limits to anon, authenticated;
grant select on public.profiles to authenticated;
-- Users may update profile details, but never their own authorization role.
grant update (email, full_name) on public.profiles to authenticated;
grant select, insert, update, delete on public.stores, public.user_integrations to authenticated;
grant select on public.subscriptions to authenticated;
grant insert, update, delete on public.plans, public.features, public.plan_features, public.plan_limits, public.subscriptions to authenticated;
