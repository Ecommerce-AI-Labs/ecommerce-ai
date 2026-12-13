
from __future__ import annotations

from urllib.parse import urlencode

import httpx


PROVIDERS = {
    "google_analytics": {
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scopes": [
            "https://www.googleapis.com/auth/analytics.readonly",
        ],
    },
    "google_ads": {
        "authorize": "https://accounts.google.com/o/oauth2/v2/auth",
        "token": "https://oauth2.googleapis.com/token",
        "scopes": [
            "https://www.googleapis.com/auth/adwords",
        ],
    },
    "meta_ads": {
        "authorize": "https://www.facebook.com/v21.0/dialog/oauth",
        "token": "https://graph.facebook.com/v21.0/oauth/access_token",
        "scopes": [
            "ads_read",
            "business_management",
        ],
    },
    "slack": {
        "authorize": "https://slack.com/oauth/v2/authorize",
        "token": "https://slack.com/api/oauth.v2.access",
        "scopes": [
            "chat:write",
            "channels:read",
        ],
    },
}


def build_authorization_url(
    provider: str,
    client_id: str,
    redirect_uri: str,
    state: str,
    scopes: list[str] | None = None,
) -> str:

    if provider not in PROVIDERS:
        raise ValueError("Unsupported OAuth provider")

    if not client_id or not redirect_uri or not state:
        raise ValueError(
            "OAuth client ID, redirect URI and state are required"
        )

    config = PROVIDERS[provider]

    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": " ".join(
            scopes or config["scopes"]
        ),
        "state": state,
    }

    if provider.startswith("google_"):
        params["access_type"] = "offline"
        params["prompt"] = "consent"

    return (
        config["authorize"]
        + "?"
        + urlencode(params)
    )


async def exchange_code(
    provider: str,
    code: str,
    client_id: str,
    client_secret: str,
    redirect_uri: str,
) -> dict:

    if provider not in PROVIDERS:
        raise ValueError("Unsupported OAuth provider")

    if not all([
        code,
        client_id,
        client_secret,
        redirect_uri,
    ]):
        raise ValueError(
            "OAuth authorization code and credentials are required"
        )

    config = PROVIDERS[provider]

    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            config["token"],
            data={
                "grant_type": "authorization_code",
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
            },
        )

        response.raise_for_status()
        data = response.json()

    if not isinstance(data, dict):
        raise RuntimeError(
            "OAuth provider returned an invalid response"
        )

    if data.get("error"):
        raise RuntimeError(
            "OAuth provider rejected the authorization code"
        )

    return data
