import httpx
from analysis.core.config import ALERT_WEBHOOK_URL
from analysis.core.logger import logger

async def send_alert(payload: dict):
    try:
        async with httpx.AsyncClient() as client:
            await client.post(ALERT_WEBHOOK_URL, json=payload, timeout=2.0)
    except Exception as e:
        logger.warning(f"Notification service unreachable: {e}")