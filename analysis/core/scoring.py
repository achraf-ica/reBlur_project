import math

def normalize_nudenet(score: float) -> float:
    return min(score / 2.0, 1.0)

def normalize_skin(score: float) -> float:
    return min(score / 1.5, 1.0)

def smooth_marqo(prob: float) -> float:
    return 1 / (1 + math.exp(-10 * (prob - 0.6)))

def compute_visual_score(nudenet_score: float, marqo_prob: float, skin_score: float) -> dict:
    nudenet_norm = normalize_nudenet(nudenet_score)
    marqo_norm = smooth_marqo(marqo_prob)
    skin_norm = normalize_skin(skin_score)

    # Max Fusion
    base_score = max(nudenet_norm, marqo_norm)

    # Asymmetric Penalty
    if marqo_norm > 0.6 and nudenet_norm < 0.15:
        base_score *= 0.85  

    # Safe Skin Amplifier
    skin_multiplier = 0.5 * skin_norm
    if nudenet_norm < 0.15:
        skin_multiplier *= 0.3  

    if base_score > 0.2:
        base_score *= (1 + skin_multiplier)

    return {
        "visual_score": round(base_score, 3),
        "nudenet_norm": round(nudenet_norm, 3),
        "marqo_norm": round(marqo_norm, 3),
        "skin_norm": round(skin_norm, 3),
    }

def apply_subtitle_boost(visual_score: float, subtitle_score: float) -> float:
    if subtitle_score <= 0:
        return visual_score
    boost_factor = min(1 + (subtitle_score * 0.15), 1.4)
    return visual_score * boost_factor

def compute_risk(fused_score: float, avg_score: float) -> str:
    if fused_score >= 0.85 or avg_score >= 0.75:
        return "high"
    elif avg_score >= 0.45:
        return "medium"
    else:
        return "low"