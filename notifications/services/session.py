"""
Session management — registration, history queries, and parent session lookups.
"""

import logging

from firebase_admin import firestore

logger = logging.getLogger(__name__)


def register_session(db, session_id: str, parent_uid: str, parent_fcm_token: str) -> dict:
    """Register a session by linking it to a parent UID and FCM token."""
    session_ref = db.collection("sessions").document(session_id)
    session_ref.set({
        "parent_uid": parent_uid,
        "parent_fcm_token": parent_fcm_token,
        "registered_at": firestore.SERVER_TIMESTAMP,
    })
    logger.info(f"Registered session {session_id} to parent {parent_uid}")
    return {"registered": True}


def get_event_history(db, session_id: str) -> list[dict]:
    """Get the last 50 events for a session, ordered by timestamp descending."""
    events_ref = db.collection("sessions").document(session_id).collection("events")
    # Get last 50 events ordered by timestamp descending
    query = events_ref.order_by("timestamp", direction=firestore.Query.DESCENDING).limit(50)
    results = query.stream()

    events = []
    for doc in results:
        data = doc.to_dict()
        # remove server_timestamp because it's a Sentinel and not JSON serializable easily
        data.pop("server_timestamp", None)
        data["id"] = doc.id
        events.append(data)

    return events


def get_parent_sessions(db, parent_uid: str) -> list[str]:
    """Get all session IDs belonging to a parent UID."""
    sessions_ref = db.collection("sessions")
    query = sessions_ref.where("parent_uid", "==", parent_uid)
    results = query.stream()

    return [doc.id for doc in results]


def verify_session_owner(db, session_id: str, parent_uid: str) -> bool:
    """Verify that a session belongs to the given parent UID.

    Returns True if the session exists and its parent_uid matches,
    False otherwise.
    """
    session_ref = db.collection("sessions").document(session_id).get()
    if not session_ref.exists:
        logger.warning(f"Session {session_id} not found during ownership check")
        return False

    session_data = session_ref.to_dict()
    owner = session_data.get("parent_uid")
    if owner != parent_uid:
        logger.warning(
            f"Ownership mismatch for session {session_id}: "
            f"requested by {parent_uid}, owned by {owner}"
        )
        return False

    return True
