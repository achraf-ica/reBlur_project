"""
Query routers — event history and session lookups.
"""

import logging

from fastapi import APIRouter, Depends, HTTPException

from notifications.core.firebase import get_db
from notifications.services.session import get_event_history, get_parent_sessions, verify_session_owner

logger = logging.getLogger(__name__)

router = APIRouter()


@router.get("/history/{session_id}")
async def get_history(session_id: str, parent_uid: str, db=Depends(get_db)):
    """Get the last 50 alert events for a given session.
    
    Requires parent_uid query param to verify session ownership.
    """
    try:
        if not verify_session_owner(db, session_id, parent_uid):
            raise HTTPException(
                status_code=403,
                detail="You do not have access to this session"
            )
        return get_event_history(db, session_id)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting history: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sessions/{parent_uid}")
async def get_sessions(parent_uid: str, db=Depends(get_db)):
    """Get all session IDs belonging to a parent user."""
    try:
        return get_parent_sessions(db, parent_uid)
    except Exception as e:
        logger.error(f"Error getting sessions: {e}")
        raise HTTPException(status_code=500, detail=str(e))
