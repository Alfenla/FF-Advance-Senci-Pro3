"""Explainable sensitivity recommendation and feedback calibration engine.
Values are starting points, not game telemetry or guaranteed outcomes.
"""
BASELINE = {"general": 180, "red_dot": 175, "2x": 170, "4x": 160, "sniper": 95, "free_look": 135}
ZOOM_WEIGHT = {"general": 1.0, "red_dot": 0.95, "2x": 0.82, "4x": 0.68, "sniper": 0.32, "free_look": 0.72}

def _number(data, key, default, low, high):
    try:
        value = float(data.get(key, default))
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be numeric")
    if not low <= value <= high:
        raise ValueError(f"{key} must be between {low} and {high}")
    return value

def generate_sensitivity(data):
    device = data.get("device") or {}
    style = data.get("play_style", "balanced")
    control = data.get("control", "two_finger")
    if style not in ("rush", "balanced", "precision"):
        raise ValueError("play_style must be rush, balanced, or precision")
    if control not in ("two_finger", "three_finger", "four_finger"):
        raise ValueError("control must be two_finger, three_finger, or four_finger")
    ram = _number(device, "ram_gb", 6, 2, 24)
    dpi = _number(device, "dpi", 420, 160, 1000)
    screen = _number(device, "screen_inches", 6.5, 4.0, 8.5)
    touch_hz = _number(device, "touch_hz", 120, 60, 480)
    fps = _number(device, "target_fps", 60, 30, 240)
    performance = device.get("performance", "mid")
    if performance not in ("entry", "mid", "high"):
        raise ValueError("performance must be entry, mid, or high")
    factors = {
        "ram": max(-3, min(3, (ram - 6) * .45)),
        "dpi": max(-4, min(4, (dpi - 420) / 100)),
        "screen": max(-2, min(2, (screen - 6.5) * 1.3)),
        "touch": max(-2, min(2, (touch_hz - 120) / 120)),
        "fps": max(-2, min(2, (fps - 60) / 60)),
        "performance": {"entry": -2, "mid": 0, "high": 1.5}[performance],
        "style": {"rush": 5, "balanced": 0, "precision": -5}[style],
        "control": {"two_finger": 0, "three_finger": 1.5, "four_finger": 2.5}[control],
    }
    values = {}
    for key, base in BASELINE.items():
        combined = (factors["ram"]*.25 + factors["dpi"]*.4 + factors["screen"]*.2
                    + factors["touch"]*.55 + factors["fps"]*.35
                    + factors["performance"]*.4 + factors["style"] + factors["control"])
        values[key] = int(round(max(0, min(200, base + combined * ZOOM_WEIGHT[key]))))
    return {
        "settings": values,
        "inputs": {"model": str(device.get("model", "Unknown"))[:80], "ram_gb": ram, "dpi": dpi,
                   "screen_inches": screen, "touch_hz": touch_hz, "target_fps": fps,
                   "performance": performance, "play_style": style, "control": control},
        "factor_summary": {k: round(v, 2) for k, v in factors.items()},
        "method": "explainable_device_playstyle_model_v2",
        "notice": "Starting-point recommendation only. Values are not measured from Free Fire and cannot guarantee headshots."
    }

def calibrate_sensitivity(data):
    current = data.get("settings")
    if not isinstance(current, dict):
        raise ValueError("settings object is required")
    overshoot = _number(data, "overshoot", 5, 0, 100)
    undershoot = _number(data, "undershoot", 5, 0, 100)
    tracking = _number(data, "tracking_score", 50, 0, 100)
    stability = _number(data, "stability_score", 50, 0, 100)
    # Positive delta raises sensitivity; excessive overshoot lowers it.
    raw = (undershoot - overshoot) * .07 + (tracking - 50) * .025 + (stability - 50) * .015
    delta = max(-5, min(5, int(round(raw))))
    updated = {}
    for key, base in BASELINE.items():
        value = _number(current, key, base, 0, 200)
        weight = .35 if key == "sniper" else (0.7 if key in ("4x", "2x") else 1.0)
        updated[key] = int(max(0, min(200, round(value + delta * weight))))
    return {"settings": updated,
            "calibration": {"overshoot": overshoot, "undershoot": undershoot,
                            "tracking_score": tracking, "stability_score": stability,
                            "applied_delta": delta},
            "method": "multi_metric_user_feedback_calibration_v2",
            "notice": "Small bounded adjustment from self-reported practice feedback. Re-test before adopting."}
