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
    MAIL_USERNAME = "xxxxxxxxxx"
    MAIL_PASSWORD = "xxxx xxxx xxxx xxxx"
    MAIL_DEFAULT_SENDER = MAIL_USERNAME
    ADMIN_EMAIL = "xxxxxxx"
    ENCRYPTION_KEY = os.environ.get("ENCRYPTION_KEY") or "my-secret-encryption-key"
    