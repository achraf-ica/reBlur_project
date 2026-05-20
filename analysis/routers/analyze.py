import time
from datetime import datetime, timezone
from fastapi import APIRouter, BackgroundTasks

# Import your central logger
from analysis.core.logger import logger

from analysis.schemas.frame import Frame
from analysis.utils import image as img_utils
from analysis.core import state, scoring, config
from analysis.services import nudenet, marqo, skin, ocr, notifier

router = APIRouter()

@router.post("/analyze")
def analyze_frame(frame: Frame, background_tasks: BackgroundTasks):
    try:
        logger.info("Frame received")

        # 1. Decode & Check Scene Change
        img = img_utils.decode_image(frame.image)
        img = img_utils.resize_for_analysis(img)
        
        if not img_utils.is_scene_changed(img, frame.stream_id):
            cached = state.get_last_result(frame.stream_id)
            if cached:
                logger.info("  Returning cached result (no scene change)")
                return cached

        # 2. Run ML Services
        detections, nudenet_score = nudenet.run_multiscale(img)
        if not detections:
            logger.info("  NUDENET: no detections")

        marqo_prob = marqo.run_multiscale(img)
        skin_score = skin.compute_score(img, nudenet_score, marqo_prob)

        # 3. Fuse Visuals
        fusion = scoring.compute_visual_score(nudenet_score, marqo_prob, skin_score)
        visual_score = fusion["visual_score"]

        logger.info(
            f"  nudenet={nudenet_score:.2f} marqo={marqo_prob:.2f} "
            f"skin={skin_score:.2f} visual={visual_score:.2f}"
        )

        # 4. Subtitles & OCR
        subtitle_text = frame.subtitle_text
        if not subtitle_text and frame.subtitle_crop:
            logger.info("  No HTML subtitles — running OCR on crop")
            subtitle_text = ocr.read_crop(frame.subtitle_crop)
        
        subtitle_score = ocr.score_text(subtitle_text)

        # 5. Final Smoothing & Risk Calculation
        fused_score = scoring.apply_subtitle_boost(visual_score, subtitle_score)
        avg_score = state.update_history(frame.stream_id, fused_score)
        risk = scoring.compute_risk(fused_score, avg_score)

        logger.info(
            f"visual={visual_score:.2f} subtitle={subtitle_score:.2f} "
            f"fused={fused_score:.2f} avg={avg_score:.2f} risk={risk}"
        )

        # 6. Build Result
        result = {
            "risk": risk,
            "visual_score": round(visual_score, 3),
            "nudenet_score": round(nudenet_score, 3),
            "marqo_prob": round(marqo_prob, 3),
            "skin_score": round(skin_score, 3),
            "subtitle_score": round(subtitle_score, 3),
            "subtitle_text": subtitle_text or "",
            "avg_score": round(avg_score, 3),
            "fusion_debug": fusion,
            "detections": detections,
        }

        # 7. Notify if High/Medium Risk
        if risk in ("high", "medium"):
            now = time.time()
            if state.can_send_alert(frame.stream_id, now):
                payload = build_alert_payload(frame, result, now)
                background_tasks.add_task(notifier.send_alert, payload)
                state.update_alert_time(frame.stream_id, now)
            else:
                # Fixed the missing 'remaining' variable for the cooldown log
                last_sent = state._last_alert_time.get(frame.stream_id, 0)
                remaining = int(config.ALERT_COOLDOWN_SECONDS - (now - last_sent))
                logger.info(f"  Alert cooldown active for {frame.stream_id} ({remaining}s remaining)")

        state.save_last_result(frame.stream_id, result)
        return result

    except Exception as e:
        logger.exception("Analyze failed")
        return {"risk": "low", "error": str(e)}

def build_alert_payload(frame: Frame, result: dict, timestamp: float) -> dict:
    return {
        "session_id": frame.stream_id,
        "risk": result["risk"],
        "visual_score": result["visual_score"],
        "nudenet_score": result["nudenet_score"],
        "marqo_prob": result["marqo_prob"],
        "skin_score": result["skin_score"],
        "subtitle_score": result["subtitle_score"],
        "subtitle_text": result["subtitle_text"],
        "avg_score": result["avg_score"],
        "fusion_debug": result["fusion_debug"],
        "latitude": frame.latitude,
        "longitude": frame.longitude,
        "page_title": frame.page_title,
        "site_url": frame.site_url,
        "timestamp": datetime.fromtimestamp(timestamp, tz=timezone.utc).isoformat(),
    }