import re
import hashlib

MIN_PASSWORD_LENGTH = 8


def check_password(password, user_name):
    """patikrina naują slaptažodį prieš išsaugant"""
    if len(password) < MIN_PASSWORD_LENGTH:
        return "too_short"
    if not re.search(r"[A-Z]", password) or not re.search(r"[0-9]", password):
        return "too_simple"
    if user_name.lower() in password.lower():
        return "contains_user_name"
    return None


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600000)
