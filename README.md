# reBlur

> AI-powered real-time content safety and parental monitoring platform.

reBlur is a multi-component content safety system designed to detect potentially inappropriate or unsafe content during a user's browsing session and notify a designated parent or guardian in real time.

The system combines multiple computer vision and machine learning techniques — including **NudeNet, Marqo, skin-region analysis, and OCR** — into a multi-signal risk scoring pipeline.

When potentially unsafe content is detected, reBlur can generate an alert containing contextual information such as the detected risk level, page metadata, subtitles, and optionally the device's geographic location.

---

## ✨ Features

- 🧠 **Multi-model content analysis**
  - NudeNet for anatomical-content detection
  - Marqo for semantic/image analysis
  - Skin-region analysis
  - OCR for subtitle/text analysis

- 🎯 **Multi-signal risk scoring**
  - Combines independent ML signals into a unified risk score
  - Supports low, medium and high-risk classifications

- 🔍 **Multi-scale image analysis**
  - Analyzes the original frame
  - Generates image crops to detect smaller regions of interest

- 🎬 **Scene-change detection**
  - Avoids unnecessarily processing identical frames
  - Reuses cached results when the scene has not changed

- 📈 **Temporal smoothing**
  - Maintains historical scores per browsing session
  - Reduces false positives caused by isolated frames

- 🔤 **OCR-based subtitle analysis**
  - Uses available subtitle text when possible
  - Falls back to OCR when only a subtitle crop is available

- 🚨 **Real-time alerts**
  - Medium/high-risk detections can trigger notifications
  - Alert cooldown prevents notification spam

- 📱 **Android parental dashboard**
  - Parent authentication
  - Device/session pairing
  - Alert history
  - Risk information and browsing context

- 🌐 **Browser extension**
  - Captures browsing frames
  - Extracts page metadata
  - Provides subtitle information

- ☁️ **Firebase integration**
  - Authentication
  - Firestore persistence
  - Firebase Cloud Messaging

---

# 🏗️ Architecture

```text
                         ┌─────────────────────┐
                         │   Browser Extension │
                         │                     │
                         │  Frame Capture      │
                         │  Subtitle Data      │
                         │  Page Metadata      │
                         └──────────┬──────────┘
                                    │
                                    │ HTTP
                                    ▼
                     ┌───────────────────────────┐
                     │     Analysis Backend      │
                     │                           │
                     │         FastAPI           │
                     │                           │
                     │       POST /analyze       │
                     └────────────┬──────────────┘
                                  │
                 ┌────────────────┼─────────────────┐
                 │                │                 │
                 ▼                ▼                 ▼
             NudeNet            Marqo        Skin Analysis
                 │                │                 │
                 └────────────────┼─────────────────┘
                                  │
                                  ▼
                           Visual Score Fusion
                                  │
                                  ▼
                               OCR
                                  │
                                  ▼
                         Subtitle/Text Score
                                  │
                                  ▼
                         Temporal Smoothing
                                  │
                                  ▼
                         Risk Classification
                                  │
                     ┌────────────┴────────────┐
                     │                         │
                    LOW                  MEDIUM / HIGH
                                               │
                                               ▼
                                     Notification Service
                                               │
                          ┌────────────────────┼─────────────────┐
                          │                    │                 │
                          ▼                    ▼                 ▼
                      Firestore              FCM          Alert Metadata
                          │                    │
                          └──────────┬─────────┘
                                     │
                                     ▼
                             Android Dashboard🔬 Analysis Pipeline

A frame goes through several stages before a final risk level is produced.

                 Incoming Frame
                       │
                       ▼
              Decode & Resize
                       │
                       ▼
               Scene Changed?
                  /        \
                NO          YES
                │            │
                ▼            ▼
          Cached Result   ML Analysis
                              │
                ┌─────────────┼─────────────┐
                │             │             │
                ▼             ▼             ▼
             NudeNet        Marqo          Skin
                │             │             │
                └─────────────┼─────────────┘
                              │
                              ▼
                       Visual Fusion
                              │
                              ▼
                           OCR/Text
                              │
                              ▼
                       Subtitle Score
                              │
                              ▼
                       Final Score
                              │
                              ▼
                    Temporal Smoothing
                              │
                              ▼
                       Risk Decision
                              │
                  ┌───────────┴───────────┐
                  │                       │
                 LOW                 MEDIUM/HIGH
                                          │
                                          ▼
                                       Alert
🧠 Machine Learning Components
NudeNet

NudeNet is used to detect anatomical regions associated with potentially explicit content.

The project applies custom weights to detected classes rather than treating every detection equally.

Highly sensitive detections contribute more strongly to the final score, while less significant detections contribute less.

The implementation also performs multi-scale analysis by evaluating the original image and generated crops.

Original Frame
      │
      ├──► NudeNet
      │
      ├──► Crop 1 → NudeNet
      │
      ├──► Crop 2 → NudeNet
      │
      ├──► Crop 3 → NudeNet
      │
      └──► ...
              │
              ▼
        Highest Score
Marqo

Marqo provides an additional semantic/image-analysis signal.

Instead of relying on a single detection model, reBlur combines Marqo's output with NudeNet and skin analysis.

This creates a more robust multi-signal classification pipeline.

Skin Analysis

Skin-region analysis provides another visual signal.

It is not treated as a standalone NSFW classifier.

Instead, its output contributes to the overall visual score alongside the other models.

🧮 Score Fusion

The system combines the different model outputs into a unified visual score.

NudeNet Score
      │
      ├──────────────┐
      │              │
Marqo Probability   │
      │              │
      ├──────────────┤
      │              │
Skin Score ──────────┘
             │
             ▼
      Visual Fusion
             │
             ▼
       Visual Score

