import cv2
import numpy as np
from analysis.core.logger import logger


def compute_score(img: np.ndarray, nudenet_score: float, marqo_prob: float) -> float:
    has_any_signal = nudenet_score > 0.3 or marqo_prob > 0.65
    if not has_any_signal:
        return 0.0

    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lower = np.array([0, 20, 70], dtype=np.uint8)
    upper = np.array([25, 255, 255], dtype=np.uint8)
    mask = cv2.inRange(hsv, lower, upper)

    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)

    total_pixels = img.shape[0] * img.shape[1]
    skin_ratio = int(np.sum(mask > 0)) / total_pixels

    if skin_ratio > 0.45:   return 1.5
    elif skin_ratio > 0.30: return 1.0
    elif skin_ratio > 0.18: return 0.4
    else:                   return 0.0