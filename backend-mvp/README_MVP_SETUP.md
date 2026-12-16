# AgencyGrid Backend MVP — implementation guide

This package contains the complete backend tree with the MVP changes applied. It is a coordinated implementation, not a set of snippets.

## Scope of this MVP

- FastAPI backend with Supabase Auth JWT verification.
- Supabase PostgreSQL as the hosted database; SQLite remains available for local tests/development when `DATABASE_URL` is omitted.
- Existing business, membership, store, billing, notification, OAuth and Shopify flows retained.
- Shopify analytics data adapter that preserves unknown costs and inventory values.
- Store-scoped daily analytics snapshots created after successful Shopify syncs.
- Multi-part deterministic business question analysis with evidence and confidence estimates.
- Persistent, user- and business-scoped AI conversations.
- Structured store, product, inventory and customer insight generation.
- Optional OpenAI fallback for questions not covered by deterministic analytics.
- Store forecasting based on recorded snapshots.
- Synchronous MVP report generation.
- Supabase Row Level Security policies for browser-facing business data.

Google Analytics, Google Ads, Meta Ads, WhatsApp, Slack and asynchronous/background job processing are not implemented as live data pipelines in this MVP. Do not treat their existing scaffolding as completed integrations.

## 1. Replace the backend folder

1. Stop the backend server.
2. Make a backup copy of your current `backend` folder.
3. Extract this package to a temporary location.
4. Replace `C:\ecommerce-ai\agencygrid-v6\backend` with the `backend` folder from this package.
5. The legacy `app/main_backup.py` is intentionally not included. Do not use it as the application entry point.

## 2. Configure environment variables

Copy `.env.example` to `.env` in the backend directory.

At minimum, configure:

- `SUPABASE_URL`: your Supabase project URL.
- `DATABASE_URL`: the PostgreSQL connection string copied from Supabase Dashboard > Project Settings > Database (or the Dashboard's Connect panel). Use the server-side database connection string and require SSL.
- `APP_ENCRYPTION_KEY`: generate a Fernet key with:

  ```powershell
  .\.venv\Scripts\python.exe -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
  ```

- `OPENAI_API_KEY`: optional. Deterministic analytics work without it; it enables the OpenAI fallback for unsupported free-form questions.
- Stripe variables only if billing is being exercised.

Never place `DATABASE_URL`, database passwords, OpenAI keys, encryption keys or Stripe secrets in frontend environment variables or source control.

## 3. Create the Supabase schema

Your `public` schema was reported empty. In Supabase Dashboard > SQL Editor, run these files in order:

1. `migrations/001_saas_foundation.sql`
2. `migrations/002_oauth_states.sql` (compatibility no-op; OAuth states are already in migration 001)
3. `migrations/003_row_level_security.sql`

The first migration creates the full SQLAlchemy schema, including the new AI conversation and analytics snapshot tables. The third migration enables RLS and creates policies for browser-facing business data. Server-only credential, subscription and OAuth-state tables intentionally have no browser access policies.

Do not run `Base.metadata.create_all()` against Supabase as a production migration mechanism.

## 4. Install dependencies and run tests

From the backend directory:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

The `pytest.ini` file limits test discovery to `tests/`, so the manual `test_openai.py` smoke-test script is not collected as a pytest test.

## 5. Start the backend

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Check:

- `http://127.0.0.1:8000/health`
- `http://127.0.0.1:8000/ready`
- `http://127.0.0.1:8000/docs`

`/ready` verifies that the configured database can be reached.

## Operational notes

- Historical snapshots begin accumulating after successful Shopify synchronisations. Forecasting cannot produce meaningful trends until enough daily snapshots exist.
- The first daily sync creates the first snapshot; repeated syncs on the same UTC date update that day's snapshot rather than creating duplicates.
- Product cost, profit, profit margin and inventory remain unknown when the source data is incomplete. They are not silently converted to zero.
- The AI endpoint currently retains the existing one-active-Shopify-store-per-business restriction. Multi-store aggregation is not part of this MVP.
- OpenAI is optional. Known analytics intents are answered deterministically; OpenAI is only used as a fallback for unsupported questions.
- Forecasts use a simple linear trend and are directional estimates, not guaranteed outcomes.
- Before a public production launch, complete a separate deployment/security review, configure backups and monitoring, validate Supabase RLS with real user JWTs, and set production secrets in the hosting platform.
