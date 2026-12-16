
from __future__ import annotations

from typing import Any

import httpx


class ShopifyAdminClient:
    def __init__(
        self,
        shop_domain: str,
        access_token: str,
        api_version: str = "2026-10",
    ) -> None:
        domain = (shop_domain or "").strip().lower()

        if "://" in domain:
            domain = domain.split("://", 1)[1]

        domain = domain.rstrip("/")

        if not domain or "/" in domain:
            raise ValueError("A valid Shopify store domain is required.")

        if not access_token or not access_token.strip():
            raise ValueError("A Shopify access token is required.")

        if not api_version or not api_version.strip():
            raise ValueError("A Shopify API version is required.")

        self.shop_domain = domain
        self.access_token = access_token.strip()
        self.api_version = api_version.strip()

        self.url = (
            f"https://{self.shop_domain}"
            f"/admin/api/{self.api_version}/graphql.json"
        )

    async def query(
        self,
        graphql_query: str,
        variables: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        if not graphql_query or not graphql_query.strip():
            raise ValueError("A Shopify GraphQL query is required.")

        headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": self.access_token,
        }

        payload = {
            "query": graphql_query,
            "variables": variables or {},
        }

        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                self.url,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()
            data = response.json()

        if not isinstance(data, dict):
            raise RuntimeError("Shopify returned an invalid response.")

        if data.get("errors"):
            # Do not include credentials or the complete response in the error.
            raise RuntimeError(
                "Shopify GraphQL returned one or more errors."
            )

        return data
