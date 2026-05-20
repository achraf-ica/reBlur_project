import cv2
import numpy as np
from PIL import Image
import torch
import timm
from analysis.utils.image import get_multiscale_crops
from analysis.core.logger import logger


logger.info("Loading Marqo NSFW classifier...")
_device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
logger.info(f"Cuda available: {torch.cuda.is_available()}")
_model = timm.create_model("hf_hub:Marqo/nsfw-image-detection-384", pretrained=True)
_model = _model.eval().to(_device)
_cfg = timm.data.resolve_model_data_config(_model)
_transforms = timm.data.create_transform(**_cfg, is_training=False)

def analyze(img: np.ndarray) -> float:
    try:
        pil = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
        tensor = _transforms(pil).unsqueeze(0).to(_device)
        with torch.no_grad():
            probs = _model(tensor).softmax(dim=-1)[0]
        return probs[0].item()
    except Exception as e:
        logger.warning(f"Marqo failed: {e}")
        return 0.0

def run_multiscale(img: np.ndarray) -> float:
    max_prob = analyze(img)
    for crop in get_multiscale_crops(img):
        crop_prob = analyze(crop)
        if crop_prob > max_prob:
            max_prob = crop_prob
    return max_prob