from collections import deque
import numpy as np
from analysis.core.config import ALERT_COOLDOWN_SECONDS

# In-memory storage
_histories: dict[str, deque] = {}
_last_alert_time: dict[str, float] = {}
_last_frames: dict[str, np.ndarray] = {}
_last_results: dict[str, dict] = {}

def get_last_result(stream_id: str) -> dict | None:
    return _last_results.get(stream_id)

def save_last_result(stream_id: str, result: dict):
    _last_results[stream_id] = result

def get_last_frame(stream_id: str) -> np.ndarray | None:
    return _last_frames.get(stream_id)

def save_last_frame(stream_id: str, frame: np.ndarray):
    _last_frames[stream_id] = frame

def update_history(stream_id: str, fused_score: float) -> float:
    if stream_id not in _histories:
        _histories[stream_id] = deque(maxlen=5)
    
    _histories[stream_id].append(fused_score)
    history_list = list(_histories[stream_id])
    weights = list(range(1, len(history_list) + 1))
    
    return sum(s * w for s, w in zip(history_list, weights)) / sum(weights)

def can_send_alert(stream_id: str, current_time: float) -> bool:
    last_sent = _last_alert_time.get(stream_id, 0)
    return (current_time - last_sent) >= ALERT_COOLDOWN_SECONDS

def update_alert_time(stream_id: str, current_time: float):
    _last_alert_time[stream_id] = current_time