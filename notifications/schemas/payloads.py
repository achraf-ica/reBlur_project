"""
Pydantic schemas for notification service payloads.
"""

from typing import Optional

from pydantic import BaseModel


class AlertPayload(BaseModel):
    """Incoming alert from the analysis service."""
    session_id: str
    risk: str
    visual_score: float
    nudenet_score: float
    marqo_prob: float
    skin_score: float
    subtitle_score: float
    subtitle_text: str
    avg_score: float
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    page_title: Optional[str] = None
    site_url: Optional[str] = None
    timestamp: str


class RegisterPayload(BaseModel):
    """Device registration payload from the Android app."""
    session_id: str
    parent_uid: str
    parent_fcm_token: str
