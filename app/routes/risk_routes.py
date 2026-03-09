from flask import Blueprint, request, jsonify
from app.utils.risk_engine import detect_risk

risk_bp = Blueprint("risk", __name__, url_prefix="/risk")


@risk_bp.route("/check", methods=["POST"])
def check_risk():
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data received"}), 400

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return jsonify({"error": "Missing latitude or longitude"}), 400

    # ✅ Call risk engine
    risk_level, score = detect_risk(lat, lng)
    return jsonify({
        "risk_level": risk_level,
        "safety_score": score
    })
