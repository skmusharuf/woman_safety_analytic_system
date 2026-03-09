from app.models import RiskZone
from math import radians, cos, sin, sqrt, atan2

def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6371  # km

    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)

    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return R * c


def detect_risk(lat, lng):
    from app.models import RiskZone

    zones = RiskZone.query.all()

    for zone in zones:
        if abs(zone.latitude - lat) < 0.01 and abs(zone.longitude - lng) < 0.01:
            return zone.risk_level, zone.risk_score

    return "LOW", 90

