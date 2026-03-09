from cryptography.fernet import Fernet
import base64
import os

key = base64.urlsafe_b64encode(os.environ.get("SECRET_KEY", "super-secret-key").encode().ljust(32)[:32])
cipher = Fernet(key)

def encrypt_data(data):
    if not data:
        return None
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(data):
    if not data:
        return None
    return cipher.decrypt(data.encode()).decode()
