from getpass import getpass
from pathlib import Path
import hashlib
import secrets

ENV_FILE = Path(__file__).parent / ".env"


def main():
    username = input("Choose a username: ").strip()
    password = getpass("Choose a password: ")
    if password != getpass("Type the password again: "):
        print("The passwords do not match, nothing was saved")
        return
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 200_000)
    session_secret = secrets.token_hex(32)
    ENV_FILE.write_text(
        f"OWLMUM_USERNAME={username}\n"
        f"OWLMUM_PASSWORD_HASH={salt.hex()}${password_hash.hex()}\n"
        f"OWLMUM_SESSION_SECRET={session_secret}\n"
    )
    ENV_FILE.chmod(0o600)
    print(f"Saved to {ENV_FILE}. Never commit this file.")


if __name__ == "__main__":
    main()
