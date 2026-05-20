"""
Firebase Admin SDK initialization and Firestore dependency.

Initializes Firebase once at import time and provides a FastAPI dependency
for injecting the Firestore client into route handlers.
"""

import logging
import os

import firebase_admin
from fastapi import HTTPException
from firebase_admin import credentials, firestore

from notifications.core.config import FIREBASE_CRED_PATH

logger = logging.getLogger(__name__)

# --------------------------------------------------
# Initialize Firebase (once, at module load)
# --------------------------------------------------
db = None

if os.path.exists(FIREBASE_CRED_PATH):
    try:
        cred = credentials.Certificate(FIREBASE_CRED_PATH)
        firebase_admin.initialize_app(cred)
        db = firestore.client()
        logger.info("Firebase Admin SDK initialized successfully.")
    except Exception as e:
        logger.error(f"Failed to initialize Firebase Admin SDK: {e}")
else:
    logger.warning(
        f"{FIREBASE_CRED_PATH} not found. "
        "Firebase features will not work until this file is provided."
    )


def get_db():
    """
    FastAPI dependency that provides the Firestore client.
    Raises HTTP 500 if Firebase was not initialized.
    """
    if not db:
        raise HTTPException(status_code=500, detail="Firebase not initialized")
    return db
