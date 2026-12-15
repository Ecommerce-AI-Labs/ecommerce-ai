
from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings

# Register all SQLAlchemy models.
# Importing models does not create or modify database tables.
from app import models as _legacy_models
from app import saas_models as _saas_models
from app import oauth_models as _oauth_models
from app import feature_models as _feature_models

from app.routers.ai import router as ai_router
from app.routers.auth import router as auth_router
from app.routers.billing import router as billing_router
from app.routers.businesses import router as businesses_router
from app.routers.forecasting import router as forecasting_router
from app.routers.health import router as health_router
from app.routers.alerts import router as alerts_router
from app.routers.inbound_webhooks import router as inbound_webhooks_router
from app.routers.integrations import router as integrations_router
from app.routers.jobs import router as jobs_router
from app.routers.notifications import router as notifications_router
from app.routers.oauth import router as oauth_router
from app.routers.reports import router as reports_router
from app.routers.schedules import router as schedules_router
from app.routers.sync import router as sync_router
from app.routers.team import invites_router, router as team_router
from app.routers.webhook_endpoints import router as webhook_endpoints_router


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
    allow_origins=[
        settings.frontend_url,
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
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
app.include_router(forecasting_router)
app.include_router(reports_router)

app.include_router(notifications_router)
app.include_router(billing_router)

# Team, alerts, scheduled reports and webhooks
app.include_router(team_router)
app.include_router(invites_router)
app.include_router(alerts_router)
app.include_router(schedules_router)
app.include_router(webhook_endpoints_router)
app.include_router(inbound_webhooks_router)
app.include_router(jobs_router)
