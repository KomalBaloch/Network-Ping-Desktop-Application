import sys,os
from cryptography.fernet import Fernet

# -----------------------------
# Detect correct BASE_DIR
# -----------------------------
if getattr(sys, 'frozen', False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    # from app/core/encryption.py → go up 3 → project root

# -----------------------------
# resource file paths
# -----------------------------
KEY_FILE = os.path.join(BASE_DIR, "resources", "secret.key")
CRED_FILE = os.path.join(BASE_DIR, "resources", "credentials.enc")


class CredentialManager:
    def __init__(self):
        if not os.path.exists(KEY_FILE):
            raise FileNotFoundError("Encryption key missing. Cannot decrypt credentials.")
        with open(KEY_FILE, "rb") as f:
            self.key = f.read()
        self.cipher = Fernet(self.key)

    def decrypt_credentials(self):
        try:
            with open(CRED_FILE, "rb") as f:
                encrypted = f.read()
            decrypted = self.cipher.decrypt(encrypted).decode("utf-8")
            user, password, dsn = decrypted.split("|")
            return user, password, dsn
        except Exception as e:
            raise Exception(f"Failed to decrypt credentials: {str(e)}")
        