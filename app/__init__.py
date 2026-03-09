from flask import Flask
from .extensions import db, mail

def create_app():
    app = Flask(__name__)

    # load config
    from .config import Config
    app.config.from_object(Config)

    db.init_app(app)
    mail.init_app(app)

    # import blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.admin_routes import admin_bp
    from app.routes.location_routes import location_bp
    from app.routes.sos_routes import sos_bp   # ✅ REQUIRED

    # register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(location_bp)
    app.register_blueprint(sos_bp)  # ✅ REQUIRED

    return app

