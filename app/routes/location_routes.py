from flask import Blueprint, request, jsonify, session
from app.extensions import db
from app.models import LocationLog
from app.utils.decorators import login_required
from datetime import datetime
from app.utils.risk_engine import detect_risk
from app.utils.auto_sos import trigger_auto_sos
# Blueprint
location_bp = Blueprint("location", __name__, url_prefix="/location")

@location_bp.route("/update", methods=["POST"])
@login_required
def update_location():

    data = request.get_json()

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return jsonify({"error": "Missing location"}), 400

    print("Location received:", lat, lng)

    # ✅ Save location only if changed
    last = LocationLog.query.filter_by(user_id=session["user_id"]) \
        .order_by(LocationLog.timestamp.desc()).first()

    if not last or abs(last.latitude - lat) > 0.0003 or abs(last.longitude - lng) > 0.0003:
        new_log = LocationLog(
            user_id=session["user_id"],
            latitude=lat,
            longitude=lng,
            timestamp=datetime.utcnow()
        )
        db.session.add(new_log)
        db.session.commit()

    # ✅ Detect risk
    risk_level, score = detect_risk(lat, lng)
    if(risk_level == "HIGH"):
        trigger_auto_sos(session["user_id"], lat, lng)
    print("Risk detected:", risk_level, score)

    return jsonify({
        "message": "Location updated",
        "risk_level": risk_level,
        "safety_score": score
    })