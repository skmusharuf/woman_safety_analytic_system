from app.extensions import db

class RiskZone(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    risk_score = db.Column(db.Integer, nullable=False)
    risk_level = db.Column(db.String, nullable=False)
    last_updated = db.Column(db.DateTime, server_default=db.func.now())
