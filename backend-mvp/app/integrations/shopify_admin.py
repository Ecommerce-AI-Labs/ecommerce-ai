
"""
Compatibility import for the Shopify Admin API client.

The canonical implementation lives in:
integrations/shopify/client.py

Keeping this module preserves existing imports such as:
from app.integrations.shopify_admin import ShopifyAdminClient
"""

from integrations.shopify.client import ShopifyAdminClient

__all__ = ["ShopifyAdminClient"]
