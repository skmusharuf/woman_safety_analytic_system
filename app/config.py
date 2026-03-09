import os
class Config:
    SECRET_KEY = "super-secret-key-change-this"
    SQLALCHEMY_DATABASE_URI = "sqlite:///womensafety.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY") or "my-secret-encryption-key"
    
    MAIL_SERVER = "smtp.gmail.com"
    MAIL_PORT = 465
    MAIL_USE_TLS = False
    MAIL_USE_SSL = True
    MAIL_USERNAME = "hbye77991@gmail.com"
    MAIL_PASSWORD = "odfe dnfj qtet atbp"
    MAIL_DEFAULT_SENDER = MAIL_USERNAME
    ADMIN_EMAIL = "admin@gmail.com"
    ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY") or "my-secret-encryption-key"
    