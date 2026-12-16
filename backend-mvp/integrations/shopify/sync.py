
from __future__ import annotations

from sqlalchemy.orm import Session


def _legacy_sync_disabled() -> None:
    raise RuntimeError(
        "The legacy global Shopify sync has been disabled. "
        "Use the store-specific endpoint "
        "POST /sync/shopify/{store_id} instead."
    )


def fetch_products():
    _legacy_sync_disabled()


def fetch_orders():
    _legacy_sync_disabled()


def fetch_customers():
    _legacy_sync_disabled()


def sync_products(db: Session):
    _legacy_sync_disabled()


def sync_orders(db: Session):
    _legacy_sync_disabled()


def sync_customers(db: Session):
    _legacy_sync_disabled()
