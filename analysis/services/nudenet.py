import os
import tempfile
import cv2
import numpy as np
from analysis.core.logger import logger
from nudenet import NudeDetector
from analysis.utils.image import get_multiscale_crops

logger.info("Loading NudeNet...")
_nudenet = NudeDetector()
logger.info("NudeNet loaded.")

# Strict Child-Safe Config
IGNORED_LABELS = {
    "FACE_FEMALE", "FACE_MALE", "FACE", "HAND", 
    "FEET_COVERED", "FEET", "ARMPITS_COVERED"
}

NSFW_LABEL_WEIGHTS: dict[str, float] = {
    "FEMALE_GENITALIA_EXPOSED":  2.5,
    "MALE_GENITALIA_EXPOSED":    2.5,
    "ANUS_EXPOSED":              2.5,  
    "FEMALE_BREAST_EXPOSED":     2.0,  
    "BUTTOCKS_EXPOSED":          1.5,
    "MALE_BREAST_EXPOSED":       0.6,  
    "BELLY_EXPOSED":             0.5,  
    "ARMPITS_EXPOSED":           0.1,  
    "FEMALE_GENITALIA_COVERED":  1.2,  
    "MALE_GENITALIA_COVERED":    1.2,  
    "ANUS_COVERED":              1.0,  
    "FEMALE_BREAST_COVERED":     0.8,  
    "BUTTOCKS_COVERED":          0.8,  
    "BELLY_COVERED":             0.2,  
}

def analyze(img: np.ndarray) -> list:
    tmp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".jpg", delete=False) as tmp:
            tmp_path = tmp.name
            cv2.imwrite(tmp_path, img)
        return _nudenet.detect(tmp_path)
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)

def compute_score(detections: list) -> float:
    score = 0.0
    for d in detections:
        label = d["class"]
        conf = d["score"]
        if label in IGNORED_LABELS:
            logger.info(f"  NUDENET ignored: {label} conf={conf:.3f}")
            continue
        weight = NSFW_LABEL_WEIGHTS.get(label, 0.0)
        if weight > 0:
            contribution = weight * conf
            score += contribution
            logger.info(f"  NUDENET scored: {label} conf={conf:.3f} weight={weight} → +{contribution:.3f}")
        else: 
            logger.info(f"  NUDENET unknown label : {label} conf={conf:.3f}")
    return score

def run_multiscale(img: np.ndarray) -> tuple[list, float]:
    best_detections = analyze(img)
    best_score = compute_score(best_detections)

    # FIX: Use enumerate(get_multiscale_crops(img)) to get an index 'i'
    for i, crop in enumerate(get_multiscale_crops(img)):
        crop_detections = analyze(crop)
        crop_score = compute_score(crop_detections)
        
        # FIX: Only log that it is the best if it actually beats the previous best_score
        if crop_score > best_score:
            logger.info(f"  NUDENET crop[{i}] is best: score={crop_score:.2f}")
            best_score = crop_score
            best_detections = crop_detections

    return best_detections, best_score