from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from engine import generate_sensitivity, calibrate_sensitivity
from database import init_db, save_profile, list_profiles, get_profile, delete_profile

BASE = Path(__file__).resolve().parent
app = Flask(__name__)
init_db()

@app.get("/")
def home():
    return send_from_directory(BASE / "static", "index.html")

@app.get("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE / "static", filename)

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "service": "FF ADVANCE SENCI PRO"})

@app.post("/api/generate")
def generate():
    data = request.get_json(silent=True) or {}
    try:
        result = generate_sensitivity(data)
        pid = save_profile(data.get("device", {}), result, data.get("profile_name", "Generated profile"))
        return jsonify({"profile_id": pid, "result": result})
    except (TypeError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.post("/api/calibrate")
def calibrate():
    data = request.get_json(silent=True) or {}
    try:
        result = calibrate_sensitivity(data)
        pid = save_profile(data.get("device", {}), result, data.get("profile_name", "Calibrated profile"))
        return jsonify({"profile_id": pid, "result": result})
    except (TypeError, ValueError) as exc:
        return jsonify({"error": str(exc)}), 400

@app.get("/api/profiles")
def profiles():
    return jsonify(list_profiles())

@app.get("/api/profiles/<int:profile_id>")
def profile(profile_id):
    item = get_profile(profile_id)
    return (jsonify(item), 200) if item else (jsonify({"error": "Profile not found"}), 404)

@app.delete("/api/profiles/<int:profile_id>")
def remove_profile(profile_id):
    return jsonify({"deleted": delete_profile(profile_id)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
