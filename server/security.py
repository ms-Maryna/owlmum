import hashlib
import secrets

ITERATIONS = 200_000


def hash_password(password):
    salt = secrets.token_bytes(16)
    password_hash = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"{salt.hex()}${password_hash.hex()}"


def check_password(password, saved):
    salt, saved_hash = saved.split("$")
    new_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode(), bytes.fromhex(salt), ITERATIONS
    ).hex()
    return secrets.compare_digest(new_hash, saved_hash)
