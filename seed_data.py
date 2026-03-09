from app import create_app
from app.extensions import db
from app.models import LocationLog, SOSEvent, UserReport

app = create_app()

with app.app_context():

    # -------- LOCATION LOGS (simulate users nearby) --------
    locations = [
        LocationLog(user_id="u1", latitude=17.385, longitude=78.4867),
        LocationLog(user_id="u2", latitude=17.3851, longitude=78.4868),
        LocationLog(user_id="u3", latitude=17.3849, longitude=78.4866),
    ]

    # -------- SOS EVENTS (simulate danger) --------
    sos_events = [
        SOSEvent(user_id="u1", latitude=17.385, longitude=78.4867),
        SOSEvent(user_id="u2", latitude=17.385, longitude=78.4867),
        SOSEvent(user_id="u3", latitude=17.385, longitude=78.4867),
    ]

    # -------- USER REPORTS (unsafe reports) --------
    reports = [
        UserReport(user_id="u1", latitude=17.385, longitude=78.4867, report_type="harassment"),
        UserReport(user_id="u2", latitude=17.385, longitude=78.4867, report_type="unsafe_area"),
        UserReport(user_id="u3", latitude=17.385, longitude=78.4867, report_type="suspicious"),
    ]

    db.session.add_all(locations)
    db.session.add_all(sos_events)
    db.session.add_all(reports)
    db.session.commit()

    print("✅ Synthetic data inserted successfully")