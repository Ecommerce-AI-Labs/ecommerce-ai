from __future__ import annotations
import httpx


class ShopifyAdminClient:
    """Shopify Admin GraphQL client configured per connected store."""

    def __init__(self, shop_domain: str, access_token: str, api_version: str = "2025-10"):
        domain = shop_domain.strip().lower()
        if "://" in domain:
            domain = domain.split("://", 1)[1]
        domain = domain.rstrip("/")
        if not domain or "/" in domain or not access_token:
            raise ValueError("A valid Shopify shop domain and access token are required")
        self.url = f"https://{domain}/admin/api/{api_version}/graphql.json"
        self.access_token = access_token

    async def query(self, query: str, variables: dict | None = None) -> dict:
        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                self.url,
                headers={
                    "Content-Type": "application/json",
                    "X-Shopify-Access-Token": self.access_token,
                },
                json={"query": query, "variables": variables or {}},
            )
            response.raise_for_status()
            data = response.json()
        if data.get("errors"):
            raise RuntimeError("Shopify GraphQL request returned errors")
        return data
