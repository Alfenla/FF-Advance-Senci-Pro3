BASELINE = {"general": 180, "red_dot": 175, "2x": 170, "4x": 160, "sniper": 95, "free_look": 135}

def _number(data, key, default, low, high):
    value = data.get(key, default)
    try:
        value = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a number")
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
    performance = device.get("performance", "mid")
    if performance not in ("entry", "mid", "high"):
        raise ValueError("performance must be entry, mid, or high")
    ram_factor = max(-4, min(4, (ram - 6) * 0.7))
    dpi_factor = max(-5, min(5, (dpi - 420) / 80))
    screen_factor = max(-3, min(3, (screen - 6.5) * 2))
    perf_factor = {"entry": -3, "mid": 0, "high": 2}[performance]
    style_factor = {"rush": 5, "balanced": 0, "precision": -6}[style]
    finger_factor = {"two_finger": 0, "three_finger": 2, "four_finger": 3}[control]
    zoom_penalty = {"general": 0, "red_dot": 0, "2x": -1, "4x": -3, "sniper": -2, "free_look": -1}
    values = {}
    for key, base in BASELINE.items():
        factor = ram_factor * .35 + dpi_factor * .45 + screen_factor * .25 + perf_factor * .35 + style_factor + finger_factor + zoom_penalty[key]
        if key == "sniper":
            factor *= .35
        values[key] = int(round(max(0, min(200, base + factor))))
    return {"settings": values, "inputs": {"ram_gb": ram, "dpi": dpi, "screen_inches": screen, "performance": performance, "play_style": style, "control": control}, "method": "bounded_device_and_playstyle_model_v1", "notice": "Recommendation only. Test in Training Ground; no guaranteed headshots."}

def calibrate_sensitivity(data):
    current = data.get("settings")
    if not isinstance(current, dict):
        raise ValueError("settings object is required")
    overshoot = _number(data, "overshoot", 5, 0, 100)
    undershoot = _number(data, "undershoot", 5, 0, 100)
    tracking = _number(data, "tracking_score", 50, 0, 100)
    delta = max(-5, min(5, round((undershoot - overshoot) * .08 + (tracking - 50) * .025)))
    updated = {}
    for key, base in BASELINE.items():
        value = _number(current, key, base, 0, 200)
        step = round(delta * (.4 if key == "sniper" else 1))
        updated[key] = int(max(0, min(200, value + step)))
    return {"settings": updated, "calibration": {"overshoot": overshoot, "undershoot": undershoot, "tracking_score": tracking, "applied_delta": delta}, "method": "user_feedback_calibration_v1", "notice": "Small adjustment based on self-reported test results. Re-test before adopting."}
