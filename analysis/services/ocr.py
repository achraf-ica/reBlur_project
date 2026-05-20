import base64
import io
import re
import cv2
import numpy as np
import pytesseract
from PIL import Image
from analysis.core.config import TESSERACT_CMD
from analysis.core.logger import logger

pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD

SUBTITLE_KEYWORDS = {
    "moan": 2.0, "gasp": 1.5, "orgasm": 2.5, "naked": 1.2, 
    "sex": 1.5, "fuck": 1.5, "breasts": 1.2
} # Add the rest of your keywords here

_COMMON_WORDS = {"a", "the", "and", "is", "it", "to", "you"}

def score_text(text: str | None) -> float:
    if not text:
        return 0.0
    score = sum(weight for kw, weight in SUBTITLE_KEYWORDS.items() if kw in text.lower())
    return score

def is_garbage(text: str) -> bool:
    if not text or len(text.strip()) < 4: return True
    words = re.findall(r"[a-zA-Z]+", text.lower())
    if not words: return True
    if not any(w in _COMMON_WORDS for w in words): return True
    return False

def read_crop(data_url: str) -> str:
    try:
        encoded = data_url.split(",", 1)[1] if "," in data_url else data_url
        raw_img = Image.open(io.BytesIO(base64.b64decode(encoded))).convert("L")
        
        # Upscale and binarize
        w, h = raw_img.size
        np_gray = np.array(raw_img.resize((w * 2, h * 2), Image.LANCZOS))
        _, mask = cv2.threshold(np_gray, 180, 255, cv2.THRESH_BINARY)
        
        text = pytesseract.image_to_string(Image.fromarray(mask), config="--psm 6").strip()
        return "" if is_garbage(text) else text
    except Exception as e:
        logger.warning(f"OCR failed: {e}")
        return ""