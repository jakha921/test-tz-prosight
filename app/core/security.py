import hashlib
import hmac
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from enum import StrEnum
from typing import Any

import jwt

from app.core.config import Settings


class UserRole(StrEnum):
    admin = "admin"
    normal = "normal"
    limited = "limited"


@dataclass(frozen=True)
class User:
    username: str
    role: UserRole
    password_hash: str


USERS: dict[str, User] = {
    "admin": User(
        username="admin",
        role=UserRole.admin,
        password_hash=(
            "pbkdf2_sha256$260000$admin-local-salt$"
            "50c2ef5f297e93209865076ac586f0ae87adf532a927fc2e712c00d5463d405c"
        ),
    ),
    "normal": User(
        username="normal",
        role=UserRole.normal,
        password_hash=(
            "pbkdf2_sha256$260000$normal-local-salt$"
            "5e4f44852dadd4404c317e79c924972a7f89cd5464ade845384a57a62c9981e1"
        ),
    ),
    "limited": User(
        username="limited",
        role=UserRole.limited,
        password_hash=(
            "pbkdf2_sha256$260000$limited-local-salt$"
            "b3eb96361330a5b26faf77e34fdc916c219de5bfa41e4407fcfcc7344561e5ff"
        ),
    ),
}


def verify_password(password: str, password_hash: str) -> bool:
    algorithm, iterations, salt, expected_digest = password_hash.split("$", maxsplit=3)
    if algorithm != "pbkdf2_sha256":
        return False

    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt.encode("utf-8"),
        int(iterations),
    ).hex()
    return hmac.compare_digest(digest, expected_digest)


def authenticate_user(username: str, password: str) -> User | None:
    user = USERS.get(username)
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user


def create_access_token(user: User, settings: Settings) -> str:
    expires_at = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    payload = {
        "sub": user.username,
        "role": user.role.value,
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str, settings: Settings) -> User | None:
    try:
        payload: dict[str, Any] = jwt.decode(
            token,
            settings.jwt_secret_key,
            algorithms=[settings.jwt_algorithm],
        )
    except jwt.PyJWTError:
        return None

    username = payload.get("sub")
    role = payload.get("role")
    user = USERS.get(str(username))
    if user is None or user.role.value != role:
        return None
    return user
