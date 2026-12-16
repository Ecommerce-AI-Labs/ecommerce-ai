
from __future__ import annotations

import httpx


class SlackClient:
    def __init__(self, bot_token: str):
        self.bot_token = bot_token

    async def send_message(self, channel: str, text: str) -> dict:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                "https://slack.com/api/chat.postMessage",
                headers={
                    "Authorization": f"Bearer {self.bot_token}"
                },
                json={
                    "channel": channel,
                    "text": text,
                },
            )

            response.raise_for_status()
            data = response.json()

        if not data.get("ok"):
            raise RuntimeError("Slack rejected the message")

        return data


class WhatsAppCloudClient:
    def __init__(
        self,
        access_token: str,
        phone_number_id: str,
        graph_version: str = "v21.0",
    ):
        self.access_token = access_token
        self.phone_number_id = phone_number_id
        self.graph_version = graph_version

    async def send_text(self, recipient: str, text: str) -> dict:
        url = (
            f"https://graph.facebook.com/"
            f"{self.graph_version}/{self.phone_number_id}/messages"
        )

        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": recipient,
            "type": "text",
            "text": {
                "preview_url": False,
                "body": text,
            },
        }

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                url,
                headers={
                    "Authorization": f"Bearer {self.access_token}"
                },
                json=payload,
            )

            response.raise_for_status()
            return response.json()
