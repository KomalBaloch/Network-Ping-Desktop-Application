from cryptography.fernet import Fernet
import os

# Edit these:
ORACLE_USER = "user"
ORACLE_PASSWORD = "password"   
ORACLE_DSN = "10.13.313.13:1009/networkdb"


# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
KEY_PATH = os.path.join(BASE_DIR, "resources", "secret.key")
ENC_PATH = os.path.join(BASE_DIR, "resources", "credentials.enc")

def generate_key():
    key = Fernet.generate_key()
    with open(KEY_PATH, "wb") as f:
        f.write(key)
    return key

def encrypt_credentials(key):
    cipher = Fernet(key)
    data = f"{ORACLE_USER}|{ORACLE_PASSWORD}|{ORACLE_DSN}".encode()
    encrypted = cipher.encrypt(data)
    with open(ENC_PATH, "wb") as f:
        f.write(encrypted)

def main():
    if not os.path.exists(KEY_PATH):
        print("Generating encryption key...")
        key = generate_key()
    else:
        print("Key already exists, loading...")
        with open(KEY_PATH, "rb") as f:
            key = f.read()

    print("Encrypting credentials...")
    encrypt_credentials(key)
    print("Done! Files created:\n - secret.key\n - credentials.enc")

if __name__ == "__main__":
    main()
