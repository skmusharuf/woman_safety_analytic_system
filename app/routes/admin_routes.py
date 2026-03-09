from flask import Blueprint, jsonify, request, render_template
from app.extensions import db
from app.models import SOSEvent,AuditLog
from app.utils.decorators import admin_required
from app.utils.risk_engine import detect_risk
from app.utils.security import decrypt_data
from app.models.user import User
# Blueprint
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


# 1️⃣ Get active SOS events
@admin_bp.route("/sos/active", methods=["GET"])
def get_active_sos():

    active_sos = SOSEvent.query.filter(
        SOSEvent.status.in_(["ACTIVE", "AUTO_TRIGGERED"])
    ).all()

    result = []

    for sos in active_sos:

        # get user info
        user = User.query.get(sos.user_id)

        phone = "N/A"
        if user and user.phone:
            try:
                phone = decrypt_data(user.phone)
            except:
                phone = "Unavailable"

        # detect risk
        risk_level = detect_risk(sos.latitude, sos.longitude)

        if risk_level == "HIGH":
            color = "red"
        elif risk_level == "MEDIUM":
            color = "orange"
        else:
            color = "green"

        result.append({
            "sos_id": sos.id,
            "user_id": sos.user_id,
            "phone": phone,
            "latitude": sos.latitude,
            "longitude": sos.longitude,
            "status": sos.status,
            "risk_level": risk_level,
            "marker_color": color,
            "created_at": sos.created_at
        })

    return jsonify({
        "count": len(result),
        "active_sos_events": result
    })

# 3️⃣ Admin map view
@admin_bp.route("/map", methods=["GET"])
def admin_map():
    return render_template("admin_map.html")

@admin_bp.route("/dashboard")
def admin_dashboard():
    return render_template("admin_dashboard.html")

@admin_bp.route("/stats")
def admin_stats():
    from datetime import datetime, timedelta

    today = datetime.utcnow().date()

    total = SOSEvent.query.count()

    today_count = SOSEvent.query.filter(
        SOSEvent.created_at >= today
    ).count()

    auto_count = SOSEvent.query.filter_by(status="AUTO_TRIGGERED").count()

    return jsonify({
        "total_sos": total,
        "today_sos": today_count,
        "auto_sos": auto_count
    })


from flask import session
from app.models.admin import Admin

@admin_bp.route("/sos/<int:sos_id>/resolve", methods=["POST"])
def resolve_sos(sos_id):
    from app.models.audit_log import log_event
    sos = SOSEvent.query.get_or_404(sos_id)
    sos.status = "RESOLVED"
    db.session.commit()

    # get admin details
    admin_id = session.get("admin_id")
    admin_name = "Unknown"

    if admin_id:
        admin = Admin.query.get(admin_id)
        if admin:
            admin_name = admin.name

    # log action
    log_event(
        action=f"SOS {sos_id} resolved by Admin: {admin_name}",
        user_id=admin_id,
        role="ADMIN"
    )

    return jsonify({"message": "SOS marked as resolved"})
@admin_bp.route("/logs")
def view_logs():
    from app.models import AuditLog
    logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(50)
    return render_template("logs.html", logs=logs)


@admin_bp.route("/analytics")
def analytics():
    from app.models import SOSEvent
    from datetime import datetime, timedelta

    last24 = datetime.utcnow() - timedelta(hours=24)

    data = {
        "total_sos": SOSEvent.query.count(),
        "last_24_hours": SOSEvent.query.filter(SOSEvent.created_at >= last24).count(),
        "auto_sos": SOSEvent.query.filter_by(status="AUTO_TRIGGERED").count(),
        "resolved": SOSEvent.query.filter_by(status="RESOLVED").count()
    }

    return jsonify(data)

@admin_bp.route("/sos/all")
def all_sos():
    events = SOSEvent.query.order_by(SOSEvent.created_at.desc()).all()
    return render_template("admin_sos_list.html", events=events)

@admin_bp.route("/")
def admin_home():
    return render_template("admin_home.html")
