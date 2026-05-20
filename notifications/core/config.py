"""
Notification service configuration.
"""

import os

# Path to Firebase service account key (relative to project root)
FIREBASE_CRED_PATH = os.environ.get("FIREBASE_CRED_PATH", "serviceAccountKey.json")
