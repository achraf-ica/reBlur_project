"""
Alert router — receives analysis alerts and triggers notifications.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException

from notifications.core.firebase import get_db
from notifications.schemas.payloads import AlertPayload
from notifications.services.alert import process_alert

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/alert")
async def receive_alert(payload: AlertPayload, db=Depends(get_db)):
    """Receive an alert from the analysis service, store it, and notify the parent."""
    try:
        return process_alert(db, payload)
    except Exception as e:
        logger.error(f"Error processing alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))
