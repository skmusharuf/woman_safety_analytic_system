from app.extensions import db
from datetime import datetime

class AuditLog(db.Model):
    __tablename__ = "audit_log"

    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(255), nullable=False)
    user_id = db.Column(db.Integer, nullable=True)
    role = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.now)

    def __repr__(self):
        return f"<AuditLog {self.id} {self.action}>"


# ✅ MUST be OUTSIDE the class
def log_event(action, user_id=None, role="SYSTEM"):
    log = AuditLog(
        action=action,
        user_id=user_id,
        role=role
    )
    db.session.add(log)
    db.session.commit()