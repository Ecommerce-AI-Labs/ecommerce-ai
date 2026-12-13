
from __future__ import annotations

from fastapi import FastAPI

from app.config import settings

# Import both model modules so SQLAlchemy registers all model metadata.
# This does not create or modify database tables.
from app import models as _legacy_models
from app import saas_models as _saas_models

from app.routers.ai import router as ai_router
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


app = FastAPI(
    title=settings.app_name,
    description=(
        "AI-powered e-commerce analytics platform "
        "with business, store and integration management."
    ),
    version="2.0.0",
)


@app.get("/", tags=["System"])
def root():
    return {
        "message": "E-commerce AI backend is running",
        "service": settings.app_name,
        "environment": settings.environment,
        "version": app.version,
    }


# System and readiness endpoints.
app.include_router(health_router)

# Authentication and account endpoints.
app.include_router(auth_router)

# Business and tenant management.
app.include_router(businesses_router)

# Store integrations and synchronisation.
app.include_router(integrations_router)
app.include_router(oauth_router)
app.include_router(sync_router)

# Analytics and AI.
app.include_router(ai_router)
app.include_router(forecasting_router)
app.include_router(reports_router)

# Notifications and subscriptions.
app.include_router(notifications_router)
app.include_router(billing_router)
