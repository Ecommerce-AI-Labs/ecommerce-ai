
from __future__ import annotations

import httpx


class GoogleAnalyticsClient:
    def __init__(self, access_token: str):
        self.access_token = access_token

    async def run_report(self, property_id: str, body: dict) -> dict:
        url = (
            f"https://analyticsdata.googleapis.com/"
            f"v1beta/properties/{property_id}:runReport"
        )

        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {self.access_token}"
                },
                json=body,
            )
            response.raise_for_status()
            return response.json()


class GoogleAdsClient:
    def __init__(
        self,
        access_token: str,
        developer_token: str,
        customer_id: str,
        login_customer_id: str | None = None,
    ):
        self.access_token = access_token
        self.developer_token = developer_token
        self.customer_id = customer_id.replace("-", "")
        self.login_customer_id = login_customer_id

    async def search(self, query: str, api_version: str = "v23") -> dict:
        url = (
            f"https://googleads.googleapis.com/{api_version}/"
            f"customers/{self.customer_id}/googleAds:searchStream"
        )

        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "developer-token": self.developer_token,
            "Content-Type": "application/json",
        }

        if self.login_customer_id:
            headers["login-customer-id"] = (
                self.login_customer_id.replace("-", "")
            )

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                url,
                headers=headers,
                json={"query": query},
            )
            response.raise_for_status()
            return response.json()


class MetaAdsClient:
    def __init__(
        self,
        access_token: str,
        api_version: str = "v21.0",
    ):
        self.access_token = access_token
        self.api_version = api_version

    async def insights(
        self,
        ad_account_id: str,
        fields: list[str],
        date_preset: str = "last_30d",
    ) -> dict:
        account = (
            ad_account_id
            if ad_account_id.startswith("act_")
            else f"act_{ad_account_id}"
        )

        url = (
            f"https://graph.facebook.com/"
            f"{self.api_version}/{account}/insights"
        )

        params = {
            "access_token": self.access_token,
            "fields": ",".join(fields),
            "date_preset": date_preset,
            "level": "account",
        }

        async with httpx.AsyncClient(timeout=45) as client:
            response = await client.get(url, params=params)
            response.raise_for_status()
            return response.json()
