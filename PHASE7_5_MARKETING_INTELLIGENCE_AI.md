# Phase 7.5 — Marketing Intelligence AI

## Delivered

- Added `POST /marketing/stores/{store_id}/ai-analysis?days=30`.
- Added `/dashboard/marketing-ai` and a matching Analytics navigation entry.
- Uses the signed-in user's saved AI provider configuration from AI Model Settings (Ollama, OpenAI-compatible, or Anthropic through the existing adapter).
- Requires authenticated store access and `view_business` permission.
- Sends a compact, store-scoped context containing provider campaign metrics and Shopify attribution aggregates to the selected model.
- Excludes ad credentials, customer identifiers, and raw order-level personal information from the model context.
- Supports a natural-language marketing question and a default strategic analysis prompt.

## Decision safeguards

- Recommendations are advisory. This endpoint does not change campaign budgets, bids, targeting, or creative.
- Provider-reported Meta and Google conversions/ROAS remain distinct; the AI is instructed not to blend them.
- Shopify UTM revenue and advertising spend are not joined into unsupported blended ROAS or CAC.
- Currency separation and attribution limitations are included in the model context and response.
- Missing data and low sample sizes must be described as uncertainty, not as evidence of success or failure.

## API

`POST /marketing/stores/{store_id}/ai-analysis?days=30`

Body:

```json
{
  "question": "Analyse performance and recommend the next experiments."
}
```

The endpoint requires an active AI provider/model saved under AI Model Settings. API keys remain encrypted in the backend and are never returned to the browser.

## Verification

- Marketing intelligence tests: 15 passed.
- Full backend suite (excluding optional `test_openai.py`): 302 passed.
- Python compilation: passed.
- Frontend production build: not run; frontend dependencies are not installed in this work session.
- Live model-provider and live advertising-account calls: not tested.
