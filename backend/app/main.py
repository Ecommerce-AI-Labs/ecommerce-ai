
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.security import (
    SecurityHeadersMiddleware, RequestBodyLimitMiddleware,
    SecurityEventLoggingMiddleware, RateLimitMiddleware,
)

# Register all SQLAlchemy models.
# Importing models does not create or modify database tables.
from app import models as _legacy_models
from app import saas_models as _saas_models
from app import oauth_models as _oauth_models
from app import feature_models as _feature_models

from app.routers.alerts import router as alerts_router
from app.routers.schedules import router as schedules_router
from app.routers.jobs import router as jobs_router
from app.routers.webhook_endpoints import router as webhook_endpoints_router
from app.routers.inbound_webhooks import router as inbound_webhooks_router
from app.routers.ai import router as ai_router
from app.routers.ai_conversations import router as ai_conversations_router
from app.routers.ai_models import router as ai_models_router
from app.routers.commerce import router as commerce_router
from app.routers.analytics import router as analytics_router
from app.routers.agency_portfolio import router as agency_portfolio_router
from app.routers.agency_onboarding import router as agency_onboarding_router
from app.routers.agency_team import router as agency_team_router
from app.routers.agency_operations import router as agency_operations_router
from app.routers.agency_projects import router as agency_projects_router
from app.routers.agency_messages import router as agency_messages_router
from app.routers.client_portal import router as client_portal_router
from app.routers.agency_deliverables import router as agency_deliverables_router
from app.routers.agency_billing import router as agency_billing_router
from app.routers.marketing import router as marketing_router
from app.routers.inventory import router as inventory_router
from app.routers.finance import router as finance_router
from app.routers.auth import router as auth_router
from app.routers.billing import router as billing_router
from app.routers.businesses import router as businesses_router
from app.routers.forecasting import router as forecasting_router
from app.routers.health import router as health_router
from app.routers.integrations import router as integrations_router
from app.routers.notifications import router as notifications_router
from app.routers.oauth import router as oauth_router
from app.routers.reports import router as reports_router
from app.routers.sync import router as sync_router
from app.routers.team import invites_router, router as team_router
from app.routers.audit_logs import router as audit_logs_router


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered e-commerce analytics platform "
        "with business, store and integration management."
    ),
    version="2.0.0",
)


# Allow the frontend to communicate with the backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=list(settings.frontend_origins),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=[
        "Authorization", "Content-Type", "Accept", "Origin",
        "X-Job-Token", "X-Request-ID", "X-Shopify-Hmac-Sha256",
        "X-Shopify-Topic", "X-Shopify-Shop-Domain", "X-Shopify-Webhook-Id",
    ],
)
# Register rate limiting inside security telemetry so 429 responses are monitored.
app.add_middleware(
    RateLimitMiddleware,
    requests_per_minute=settings.api_rate_limit_per_minute,
    auth_requests_per_minute=settings.auth_rate_limit_per_minute,
)
app.add_middleware(SecurityEventLoggingMiddleware)
app.add_middleware(
    RequestBodyLimitMiddleware,
    max_bytes=settings.max_request_body_bytes,
)
app.add_middleware(
    SecurityHeadersMiddleware,
    environment=settings.environment,
)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "E-commerce AI backend is running",
        "service": settings.app_name,
        "environment": settings.environment,
        "version": app.version,
    }


app.include_router(health_router)
app.include_router(auth_router)
app.include_router(businesses_router)

app.include_router(integrations_router)
app.include_router(oauth_router)
app.include_router(sync_router)

app.include_router(ai_router)
app.include_router(ai_conversations_router)
app.include_router(ai_models_router)
app.include_router(commerce_router)
app.include_router(analytics_router)
app.include_router(agency_portfolio_router)
app.include_router(agency_onboarding_router)
app.include_router(agency_team_router)
app.include_router(agency_operations_router)
app.include_router(agency_projects_router)
app.include_router(agency_messages_router)
app.include_router(client_portal_router)
app.include_router(agency_deliverables_router)
app.include_router(agency_billing_router)
app.include_router(marketing_router)
app.include_router(inventory_router)
app.include_router(finance_router)
app.include_router(forecasting_router)
app.include_router(reports_router)
app.include_router(alerts_router)
app.include_router(schedules_router)
app.include_router(jobs_router)
app.include_router(webhook_endpoints_router)
app.include_router(inbound_webhooks_router)

app.include_router(notifications_router)
app.include_router(billing_router)

# Agency team and membership management
app.include_router(team_router)
app.include_router(invites_router)
app.include_router(audit_logs_router)
