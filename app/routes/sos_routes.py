
from flask import Blueprint, request, jsonify,render_template
from app.extensions import db
from app.models import SOSEvent, RiskZone
from flask_mail import Message
from app.extensions import mail
from datetime import datetime, timedelta
from app.utils.decorators import login_required
from flask import session  # ✅ add at top
from flask import current_app

sos_bp = Blueprint("sos", __name__, url_prefix="/sos")
@sos_bp.route("/page")
def sos_page():
    return render_template("user_sos.html")
SOS_COOLDOWN_MINUTES = 5
@sos_bp.route("/trigger", methods=["POST"])

def trigger_sos():
    data = request.get_json(silent=True)
    print("Incoming JSON:", data)


    # ✅ get user from session (secure)
    user_id = session.get("user_id", "gesture_user")

    lat = data.get("lat")
    lng = data.get("lng")

    if lat is None or lng is None:
        return jsonify({"error": "Missing required fields"}), 400

    # 🔒 RATE LIMIT CHECK
    last_sos = (
        SOSEvent.query
        .filter_by(user_id=user_id)
        .order_by(SOSEvent.created_at.desc())
        .first()
    )

    if last_sos:
        time_diff = datetime.utcnow() - last_sos.created_at
        if time_diff < timedelta(minutes=SOS_COOLDOWN_MINUTES):
            return jsonify({
                "error": "SOS already triggered recently",
                "retry_after_seconds": int(
                    (timedelta(minutes=SOS_COOLDOWN_MINUTES) - time_diff).total_seconds()
                )
            }), 429

    # ✅ CREATE SOS EVENT
    sos = SOSEvent(
        user_id=user_id,
        latitude=lat,
        longitude=lng,
        status="ACTIVE"
    )

    db.session.add(sos)
    db.session.commit()

    # 🔐 EMAIL ALERTS
    from app.models import User, AuditLog
    from app.utils.security import decrypt_data

    user = User.query.get(user_id)

    recipients = [current_app.config["ADMIN_EMAIL"]]
  # ← your real admin email

    # safely decrypt emails
    if user.emergency_email_1:
        recipients.append(decrypt_data(user.emergency_email_1))

    if user.emergency_email_2:
        recipients.append(decrypt_data(user.emergency_email_2))

    msg = Message(
        subject="🚨 EMERGENCY SOS ALERT",
        recipients=recipients,
        sender=current_app.config["MAIL_USERNAME"]
    )

    msg.body = f"""
SOS ALERT!

User ID: {user.id}

Location:
Latitude: {lat}
Longitude: {lng}

Google Maps:
https://www.google.com/maps?q={lat},{lng}

Time: {datetime.utcnow()}
"""

    mail.send(msg)

    # 🧾 AUDIT LOG
    log = AuditLog(
        action="SOS Triggered",
        actor=str(user_id)
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({
        "message": "SOS triggered successfully",
        "sos_id": sos.id
    }), 200
@sos_bp.route("/history",strict_slashes=False)
def sos_history():
    user_id = session.get("user_id")

    if not user_id:
        return "User not logged in", 401

    events = SOSEvent.query.filter_by(user_id=user_id)\
        .order_by(SOSEvent.created_at.desc()).all()

    return render_template("sos_history.html", events=events)
@sos_bp.route("/check")
def check_sos():
    active = SOSEvent.query.filter(
        SOSEvent.status.in_(["ACTIVE","AUTO_TRIGGERED"])
    ).first()

    return jsonify({"active": bool(active)})