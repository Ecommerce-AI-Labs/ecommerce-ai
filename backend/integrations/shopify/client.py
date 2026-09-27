import os

import httpx
from dotenv import load_dotenv

load_dotenv()


class ShopifyClient:
    def __init__(self):
        self.store_domain = os.getenv("SHOPIFY_STORE_DOMAIN")
        self.client_id = os.getenv("SHOPIFY_CLIENT_ID")
        self.client_secret = os.getenv("SHOPIFY_CLIENT_SECRET")
        self.api_version = os.getenv("SHOPIFY_API_VERSION")

        if not self.store_domain:
            raise ValueError("SHOPIFY_STORE_DOMAIN is not configured")

        if not self.client_id:
            raise ValueError("SHOPIFY_CLIENT_ID is not configured")

        if not self.client_secret:
            raise ValueError("SHOPIFY_CLIENT_SECRET is not configured")

        if not self.api_version:
            raise ValueError("SHOPIFY_API_VERSION is not configured")

        self.access_token = None

    def get_access_token(self):
        url = (
            f"https://{self.store_domain}"
            f"/admin/oauth/access_token"
        )

        response = httpx.post(
            url,
            data={
                "grant_type": "client_credentials",
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
            timeout=30.0,
        )

        response.raise_for_status()

        data = response.json()

        self.access_token = data["access_token"]

        return self.access_token

    def query(
        self,
        graphql_query: str,
        variables: dict | None = None,
    ):
        if not self.access_token:
            self.get_access_token()

        url = (
            f"https://{self.store_domain}"
            f"/admin/api/{self.api_version}/graphql.json"
        )

        headers = {
            "Content-Type": "application/json",
            "X-Shopify-Access-Token": self.access_token,
        }

        response = httpx.post(
            url,
            headers=headers,
            json={
                "query": graphql_query,
                "variables": variables or {},
            },
            timeout=30.0,
        )

        response.raise_for_status()

        data = response.json()

        if data.get("errors"):
            raise RuntimeError(
                f"Shopify GraphQL errors: {data['errors']}"
            )

        return data