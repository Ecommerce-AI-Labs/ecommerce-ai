# AgencyGrid

AgencyGrid is an e-commerce business intelligence workspace built on Next.js App Router, React, TypeScript, Tailwind CSS, Drizzle ORM and PostgreSQL. The public marketing site remains available without external-service credentials. Authenticated data is not fabricated: dashboards describe what is and is not connected, and inventory APIs require a verified Supabase identity and workspace membership.

## What this repository contains

- Public landing, product storytelling, feature/agency/pricing/FAQ/contact sections, accessible reduced-motion fallbacks, and optional client-only WebGL.
- Supabase SSR client/proxy and email/password auth screens (registration, login, email callback, recovery, password update) gated by project URL and publishable key.
- Drizzle schema for profiles, business/agency workspaces, membership, products, stock movements, orders, and financial transactions.
- Workspace-scoped product/inventory APIs, dashboard empty states, and SQL for Supabase Row Level Security.
- Env-gated Stripe, Shopify, and AI integration entry points. External connection state is never represented as successful without credentials/handshake.

No FastAPI service, legacy AI provider, Supabase project URL/key, Stripe keys/price IDs, Shopify app credentials, customer records, or real analytics source existed in the audited repository. This code does not claim those services have been tested or that live analytics are available.

## Requirements

- Node.js 20.9+ (Next.js 16) and npm.
- PostgreSQL, configured with `DATABASE_URL`.
- Optional Supabase project for registration, email verification, sessions, recovery, and authenticated data. Use the project's URL and publishable key; never put a service-role/secret key in a browser variable.

## Setup

```bash
cp .env.example .env.local
# Set DATABASE_URL. Add Supabase URL/publishable key to enable auth.
npm install
npx drizzle-kit push
npm run dev
```

The default Drizzle URL is local PostgreSQL (`postgres:postgres@127.0.0.1:5432/app_db`); replace it for your environment. The project runtime's health endpoint is `GET /api/health` and checks PostgreSQL.

### Supabase setup

1. Create/use the existing Supabase project, set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY`.
2. Apply `supabase/migrations/0001_agencygrid_rls.sql` in the Supabase SQL editor or Supabase CLI. Review the policies against the deployment database before production.
3. Enable email/password auth and configure the email confirmation redirect allow-list to include `http://localhost:3000/auth/callback` and your production `/auth/callback` URL.
4. Set a strong production secret for database connections; do not expose Supabase secret/service-role keys to browser code.
5. After confirmation, complete onboarding to create the first workspace. No user is provisioned automatically by this repository.

If the Supabase settings are absent, public pages work and auth pages explain the required setup; they do not pretend a registration or login succeeded.

## Pricing and billing

Plan names/features and placeholder price state are centralized in `src/lib/pricing.ts`. Price amounts and quotas were not provided and are intentionally not invented. Stripe checkout is not enabled by this baseline because no Stripe price IDs or credentials were supplied. Use test-mode keys only while configuring; verify webhook signatures and entitlements server-side before billing production users.

## Integrations

- **Shopify:** this repository has no existing OAuth app or Shopify backend. Store connection is shown as not configured. Add the app client credentials, allowed callback URLs, and encrypted credential storage before enabling OAuth/sync.
- **AI:** an AI request must only use workspace-scoped actual records. Set `AI_API_KEY`, `AI_BASE_URL`, and `AI_MODEL` for an OpenAI-compatible provider. Without them, the assistant reports that it is unavailable rather than making up analysis.
- **FastAPI:** no Python backend or routes were present at audit. The Next.js route handlers are the implemented app API; `BACKEND_API_URL` is only a documented future integration point.

## Database and tenant security

`src/db/schema.ts` is the Drizzle model. `npx drizzle-kit push` applies the model to the configured Postgres database. The Supabase RLS migration adds per-workspace access policies and a security-definer membership helper. The application server also resolves the user from the verified Supabase cookie and verifies workspace membership; client-sent user IDs or role claims are not authorization inputs. Review all SQL and connection-role assumptions before production. Do not disable RLS.

## Verification

```bash
npx next typegen
npm exec tsc -- --noEmit --pretty false
npm run build
```

The managed preview healthcheck additionally verifies `/api/health` against PostgreSQL. External-auth, email delivery, Stripe webhooks, Shopify OAuth, and AI model calls require real test credentials and cannot be claimed tested without them.

## Files

- `PROGRESS.md` — phase status, verified work, constraints and known outstanding work.
- `.env.example` — variable names and safe local defaults only.
- `src/lib/pricing.ts` — single plan/pricing configuration.
- `supabase/migrations/` — RLS and Supabase-specific auth SQL.
- `drizzle.config.ts` / `src/db/schema.ts` — environment-driven Drizzle configuration and database model.
