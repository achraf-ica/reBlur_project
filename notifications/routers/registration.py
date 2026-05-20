"""
Registration router — links a session to a parent device.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException

from notifications.core.firebase import get_db
from notifications.schemas.payloads import RegisterPayload
from notifications.services.session import register_session

logger = logging.getLogger(__name__)

router = APIRouter()


@router.post("/register")
async def register_device(payload: RegisterPayload, db=Depends(get_db)):
    """Register a child session to a parent UID with their FCM token."""
    try:
        return register_session(
            db,
            session_id=payload.session_id,
            parent_uid=payload.parent_uid,
            parent_fcm_token=payload.parent_fcm_token,
        )
    except Exception as e:
        logger.error(f"Error registering device: {e}")
        raise HTTPException(status_code=500, detail=str(e))
