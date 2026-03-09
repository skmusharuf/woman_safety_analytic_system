from datetime import datetime, timedelta
from app.extensions import db, mail
from app.models import SOSEvent, User, AuditLog
from flask_mail import Message
from flask import current_app
from app.utils.security import decrypt_data


AUTO_SOS_COOLDOWN_MINUTES = 0.5


def trigger_auto_sos(user_id, lat, lng):
    # Prevent spam auto SOS
    last = (
        SOSEvent.query
        .filter_by(user_id=user_id)
        .order_by(SOSEvent.created_at.desc())
        .first()
    )

    if last:
        diff = datetime.utcnow() - last.created_at
        if diff < timedelta(minutes=AUTO_SOS_COOLDOWN_MINUTES):
            return False

    # create SOS event
    sos = SOSEvent(
        user_id=user_id,
        latitude=lat,
        longitude=lng,
        status="AUTO_TRIGGERED",
        created_at=datetime.utcnow()
    )

    db.session.add(sos)
    db.session.commit()

    # send alerts
    user = User.query.get(user_id)

    recipients = [current_app.config["ADMIN_EMAIL"]]

    if user.emergency_email_1:
        recipients.append(decrypt_data(user.emergency_email_1))

    if user.emergency_email_2:
        recipients.append(decrypt_data(user.emergency_email_2))

    msg = Message(
        subject="🚨 AUTO SOS ALERT — HIGH RISK AREA",
        recipients=recipients
    )

    msg.body = f"""
AUTO SOS TRIGGERED

User entered HIGH risk area.

User ID: {user.id}

Location:
https://www.google.com/maps?q={lat},{lng}

Time: {datetime.utcnow()}
"""

    try:
      mail.send(msg)
    except Exception as e:
      print("Email failed:", e)

    # audit log
    log = AuditLog(
        action="AUTO SOS Triggered",
        role=str(user_id)
    )
    db.session.add(log)
    db.session.commit()

    return True
