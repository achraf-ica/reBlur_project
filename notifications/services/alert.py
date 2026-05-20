"""
Alert processing — stores events in Firestore and sends FCM push notifications.
"""

import logging
import uuid

from firebase_admin import firestore, messaging

from notifications.schemas.payloads import AlertPayload

logger = logging.getLogger(__name__)


def process_alert(db, payload: AlertPayload) -> dict:
    """
    Process an incoming alert:
    1. Save the event to Firestore under sessions/{session_id}/events/
    2. Look up the parent's FCM token and send a push notification

    Returns dict with 'sent' status and 'event_id'.
    """
    session_id = payload.session_id

    # Save event to Firestore
    auto_id = str(uuid.uuid4())
    event_ref = (
        db.collection("sessions")
        .document(session_id)
        .collection("events")
        .document(auto_id)
    )

    event_data = payload.model_dump()
    event_data["server_timestamp"] = firestore.SERVER_TIMESTAMP
    event_ref.set(event_data)

    # Look up parent FCM token
    session_ref = db.collection("sessions").document(session_id).get()
    if session_ref.exists:
        session_data = session_ref.to_dict()
        fcm_token = session_data.get("parent_fcm_token")

        if fcm_token:
            # Send FCM push notification (Data-only so Android always intercepts it)
            message = messaging.Message(
                data={
                    "session_id": session_id,
                    "risk": payload.risk,
                    "latitude": str(payload.latitude) if payload.latitude is not None else "",
                    "longitude": str(payload.longitude) if payload.longitude is not None else "",
                    "visual_score": str(payload.visual_score),
                    "avg_score": str(payload.avg_score),
                    "subtitle_text": payload.subtitle_text or "",
                    "page_title": payload.page_title or "",
                    "site_url": payload.site_url or "",
                    "timestamp": payload.timestamp,
                },
                token=fcm_token,
            )
            try:
                messaging.send(message)
                logger.info(f"FCM message sent to {fcm_token} for session {session_id}")
            except Exception as e:
                logger.error(f"Failed to send FCM message: {e}")

    return {"sent": True, "event_id": auto_id}
