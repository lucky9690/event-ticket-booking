import bcrypt


def hash_password(password: str) -> str:
    """Turn a plain password into a salted bcrypt hash that is safe to store."""
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()