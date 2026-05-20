import base64
import cv2
import numpy as np
from analysis.core import state, config
from analysis.core.logger import logger

def decode_image(data_url: str) -> np.ndarray:
    if "," in data_url:
        _, encoded = data_url.split(",", 1)
    else:
        encoded = data_url

    img_bytes = base64.b64decode(encoded)
    np_arr = np.frombuffer(img_bytes, np.uint8)
    img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("cv2.imdecode returned None — bad image data")
    return img

def resize_for_analysis(img: np.ndarray) -> np.ndarray:
    return cv2.resize(img, config.TARGET_RESOLUTION)

def is_scene_changed(img: np.ndarray, stream_id: str) -> bool:
    thumb = cv2.resize(img, (64, 36))
    thumb_gray = cv2.cvtColor(thumb, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0

    last_frame = state.get_last_frame(stream_id)
    if last_frame is None:
        state.save_last_frame(stream_id, thumb_gray)
        return True

    diff = np.mean(np.abs(thumb_gray - last_frame))
    changed = diff >= config.SCENE_CHANGE_THRESHOLD

    logger.info(f"  SCENE: diff={diff:.4f} {'CHANGED' if changed else 'SAME — skipping'}")

    if changed:
        state.save_last_frame(stream_id, thumb_gray)

    return changed

def get_multiscale_crops(img: np.ndarray) -> list[np.ndarray]:
    h, w = img.shape[:2]
    half_h, half_w = h // 2, w // 2
    crops = []

    quadrants = [
        img[0:half_h,  0:half_w],
        img[0:half_h,  half_w:w],
        img[half_h:h,  0:half_w],
        img[half_h:h,  half_w:w],
    ]

    cx1, cx2 = int(w * 0.20), int(w * 0.80)
    cy1, cy2 = int(h * 0.20), int(h * 0.80)
    center_crop = img[cy1:cy2, cx1:cx2]

    for crop in quadrants + [center_crop]:
        if crop.size > 0:
            crops.append(cv2.resize(crop, config.TARGET_RESOLUTION, interpolation=cv2.INTER_LINEAR))

    return crops