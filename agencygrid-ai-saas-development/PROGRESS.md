# AgencyGrid build progress

## Repository audit

- **Starting point:** Next.js 16.4 / React 19 / TypeScript / Tailwind 4 starter with Drizzle + `pg`, an empty Drizzle schema, one PostgreSQL health route, and a placeholder home page.
- **Preserved:** App Router, Tailwind pipeline, PostgreSQL pool/Drizzle client, and `/api/health`.
- **Not present at audit:** Supabase keys/client/auth, a business schema, FastAPI/Python backend, Shopify/Stripe/AI integrations, UI kit, tests, README, `.gitignore`, or environment template.
- **Configured key (name only):** `DATABASE_URL`. No Supabase, Stripe, Shopify, or AI service keys were available to test.

## Plan and risks

1. Keep public marketing routes independent from credentials and database availability.
2. Add the smallest useful tenant-aware PostgreSQL model, a Supabase SSR integration boundary, and RLS policy migration. Never accept a client-provided user/role as authority.
3. Implement the public launch site and a lightweight, empty-state-first application shell. No fictional analytics, commerce activity, reviews, or connections.
4. Make inventory CRUD database-backed but require a verified Supabase user and workspace membership.
5. Provide credential-gated API scaffolding for AI, Stripe, and Shopify; do not simulate success.
6. Document setup, required credentials, incomplete dependencies, and verification honestly.

**Potential breaking changes:** replacing the starter homepage and metadata; converting Drizzle configuration from hard-coded JSON to environment-driven TypeScript; new schema push creates tables but does not delete existing data; private dashboard routes will redirect unauthenticated visitors. No existing business/auth behavior was found to remove.

## Status

- [x] Phase 1 — repository audit and implementation plan.
- [ ] Phase 2 — schema, RLS migration, Supabase SSR auth, onboarding.
- [ ] Phase 3 — public website and reduced-motion-aware motion system.
- [ ] Phase 4 — dashboard, inventory, finance foundations.
- [ ] Phase 5 — agency/report/settings foundations.
- [ ] Phase 6 — AI, Shopify, Stripe credential-gated integrations.
- [ ] Phase 7 — final type generation, TypeScript, production build, runtime healthcheck, docs and ZIP.

## Verification log

- Starter `build_and_start`: passed before edits.
- Final verification will be recorded after type generation, TypeScript, production build, and managed runtime healthcheck.

## Outstanding constraints

- Supabase project URL and publishable key are required for real registration, email confirmation, login, recovery, and persistent auth. These values were not available in the audited environment.
- Real user/business records require Supabase auth and onboarding completion; demo data is not seeded.
- A FastAPI backend was not in the repository. The app uses Next.js route handlers and Drizzle rather than silently replacing or inventing an absent backend.
- Stripe secret/webhook keys, Shopify app credentials/store, and an AI provider key/model are not configured; their completion and external-service tests remain outstanding.
- Supabase RLS SQL is supplied for deployment; local schema push alone cannot validate Supabase Auth/RLS behavior.
