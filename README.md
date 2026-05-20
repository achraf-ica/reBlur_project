# reBlur Ecosystem

This repository now contains the reBlur Backend services and Android Dashboard integration.

## Architecture
1. **NSFW Backend (`backend.py`)**: Runs on port 5000. Uses Marqo, NudeNet, Skin, and OCR models to evaluate visual risk.
2. **Notification Service (`notification_service.py`)**: Runs on port 5001. Handles device pairing, saves alerts to Firestore, and pushes FCM notifications to the parent's device.
3. **Android App (`reBlurAndroid`)**: A dashboard app allowing parents to monitor their child's sessions, view alert history, and locate where alerts occurred.

## Setup Instructions

### 1. Firebase Setup
To use notifications and the Android app, you must link them via Firebase:
1. Go to the [Firebase Console](https://console.firebase.google.com/) and create a project.
2. Under "Project Settings > Service accounts", generate a new private key.
3. Save it as `serviceAccountKey.json` in this directory (next to `notification_service.py`).
4. Add an Android app to the Firebase project with package name `com.example.reblur`.
5. Download the `google-services.json` file and place it in the Android project at `reBlurAndroid/app/google-services.json`.

### 2. Running the Backend Services
Install dependencies:
```bash
pip install fastapi uvicorn firebase-admin httpx pydantic opencv-python numpy pytesseract timm torch Pillow
```

Start the primary NSFW backend:
```bash
uvicorn analysis.main:app --port 8000
uvicorn notifications.main:app --port 5001

```

### 3. Running the Android App
1. Open Android Studio and select "Open an existing project".
2. Navigate to the generated `reBlurAndroid` directory and open it.
3. Ensure `google-services.json` is correctly placed in `app/`.
4. Run the project on an emulator or physical device. 

> Note: To test locally against your development machine, ensure the emulator can reach the backend. In `AppModule.kt`, the Base URL is set to `http://10.0.2.2:5001/` by default for the Android Emulator. If testing on a physical device, change this to your computer's local IP address (e.g. `192.168.1.X`).

### 4. Chrome Extension
1. Go to `chrome://extensions/`.
2. Enable "Developer mode".
3. Click "Load unpacked" and select the extension folder containing `content.js` and `manifest.json`.

## Pairing Flow Walkthrough

1. Open the reBlur Android App.
2. Log in or register an account.
3. On the Dashboard, click **Pair**. 
4. A QR code will be generated containing a unique `session_id`. (You can scan this from another phone to test the flow, or simply read the ID off the screen).
5. Once scanned (or configured manually), the `/register` endpoint pairs the `session_id` with your parent account UID and FCM Token.
6. Configure the Chrome Extension's `stream_id` to match the generated `session_id`.
7. Now, when the Chrome extension detects NSFW content, it will trigger the backend, which pings the notification service, resulting in a push notification arriving on your phone.
