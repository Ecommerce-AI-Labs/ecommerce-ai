# Agency Grid

Agency Grid is a single Next.js App Router application for the public marketing site, authentication, and the commerce analytics workspace. It uses TypeScript, Tailwind CSS 4, Framer Motion, Recharts, and Supabase Auth/Row Level Security. When Supabase environment values are absent, a realistic preview mode keeps the marketing site and dashboard usable.

## Run locally

1. Install dependencies with `npm install`.
2. Copy `.env.example` to `.env.local` and set `NEXT_PUBLIC_SUPABASE_URL` and `NEXT_PUBLIC_SUPABASE_ANON_KEY` from your Supabase project. `DATABASE_URL` is only needed for the existing Drizzle tooling.
3. Apply `supabase/migrations/20260402000000_agency_grid.sql` in the Supabase SQL editor (or with the Supabase CLI), then run `supabase/seed.sql` to create the default plans, features, tier mappings, and limits.
4. In Supabase Auth, add your local and deployed URLs to the allowed redirect URLs. Enable Google in Auth → Providers and add its OAuth credentials to Supabase.
5. Start the app with `npm run dev` and open `http://localhost:3000`.

Without Supabase keys, use **Explore the live preview** on `/login` to open a demo dashboard. Demo data is intentionally local and is not persisted.

## App map

- `/` — landing page
- `/pricing` — public pricing sourced from the same plan catalog as in-app billing
- `/login`, `/signup`, `/forgot-password`, `/onboarding` — shared Supabase auth and first-run setup
- `/dashboard` and `/dashboard/[section]` — responsive workspace, charts, integrations, and billing
- `/admin/plans` — admin-only feature/plan matrix editor
- `/api/billing/checkout`, `/api/integrations/connect`, `/api/ai/chat` — integration-ready endpoint stubs
- `src/lib/data.ts` — typed fixtures and mock data; `src/lib/data/server.ts` — Supabase-backed service boundary with fixture fallback

## Plans, features, and entitlements

Supabase is the source of truth for `plans`, `features`, `plan_features`, `plan_limits`, and `subscriptions`. Public plan reads fall back to the typed catalog in `src/lib/data.ts` when Supabase is not configured. New Auth users receive a `profiles` record and the Starter subscription through the migration trigger.

### Move a feature between tiers

1. Sign in as a user whose `profiles.role` is `admin`.
2. Open `/admin/plans`.
3. Toggle the feature’s checkbox under the destination plan (and untick it under the old plan if appropriate), then choose **Save changes**.
4. The plan-feature join rows update through the admin API. Public pricing and client/server feature gates read the updated catalog without a redeploy.

To grant the first admin after signup, run this once in the Supabase SQL editor:

```sql
update public.profiles set role = 'admin' where email = 'you@yourcompany.com';
```

All app tables have RLS enabled. Users can read their own subscription and manage only their own stores/connections; plan and feature writes are restricted to admins.

### Add a feature

1. Add its stable `snake_case` key, title, description, category, and status to `featureSeed` in `src/lib/data.ts`.
2. Add the matching row to `supabase/seed.sql` and apply the insert/upsert, or insert the row directly in Supabase.
3. Assign it to a tier in `/admin/plans` (or insert into `plan_features`). Use `coming_soon` for roadmap features; the `FeatureGate` component renders a locked preview and notification action for those.
4. Add a sidebar route or wrap the relevant view with `<FeatureGate feature="your_feature_key">` when exposing its UI.

`useEntitlements()` is the client access hook. `hasFeature(userId, featureKey)` is the server helper. Both use the same plan-feature mappings.

## Add an animation

Use the shared wrappers in `src/components/motion.tsx` so animation and reduced-motion behaviour stay consistent:

```tsx
<Reveal><YourCard /></Reveal>
<Stagger className="grid gap-4">{items.map((item) => <Reveal key={item.id}>{item.name}</Reveal>)}</Stagger>
```

`CountUp`, `MagneticButton`, `PageTransition`, `ScrollProgress`, `Marquee`, `GridPulse`, and `Parallax` cover the other common patterns. Named variants and durations live in `src/lib/motion.ts`. The CSS also respects `prefers-reduced-motion`.

## Change the brand

Edit `src/config/brand.ts` to change the exact brand name, tagline, support email, canonical URL, and description. The name and tagline flow into metadata, Open Graph, landing/auth copy, and footer contact details. The SVG mark is in `src/components/logo.tsx`; the favicon is `public/favicon.svg`. Design tokens are in `src/config/design-tokens.ts` and are wired into `tailwind.config.ts`; the Tailwind 4 CSS theme variables live in `src/app/globals.css`.

## Validation

The app is built for the Next.js App Router. Run `npx next typegen`, `npm exec tsc -- --noEmit --pretty false`, and `npm run build` to validate before deployment.

## AI model settings (Phase 4 UI)

The dashboard includes **AI → AI model settings**. It uses the FastAPI provider endpoints through a same-origin Next.js proxy, forwarding the signed-in Supabase access token server-side.

Set `AGENCYGRID_BACKEND_URL` in the Next.js server environment to the FastAPI base URL (for local development, `http://127.0.0.1:8000`). Do not prefix this variable with `NEXT_PUBLIC_`. Start FastAPI and Next.js, sign in, then open `/dashboard/ai-models`. Choose a provider, discover models, select or enter the model ID, test the saved connection, and use **Save & activate**.

For Ollama on the same machine as FastAPI, use `http://127.0.0.1:11434`. If FastAPI runs on another computer or in the cloud, `127.0.0.1` points to that server, not the PC running Ollama; configure a secure, authenticated network route instead. Do not expose Ollama directly to the public internet.

### Live AI chat routing

Authenticated dashboard chat requests are forwarded by the Next.js server to `POST /ai/providers/chat`. The backend resolves the signed-in user's saved provider, endpoint, model, and encrypted API key; credentials are never sent to the browser. Requests include up to 30 recent user/assistant turns, and the backend rejects invalid roles or requests without a saved model. The public landing-page assistant remains an illustrative, non-authenticated product preview.
