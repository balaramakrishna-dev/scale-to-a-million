"""Password hashing and token handling. Nothing in here touches the database."""

import hashlib
import secrets
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

import jwt
from anyio import to_thread
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.core.config import Settings

_hasher = PasswordHasher()

# Used when a login email does not exist, so the request still spends the same
# time verifying a hash. Otherwise response time would reveal which emails exist.
_DUMMY_HASH = _hasher.hash("dummy-password-for-timing")


async def hash_password(password: str) -> str:
    """Hash a password with Argon2.

    Argon2 is slow on purpose (tens of milliseconds of CPU), which makes stolen
    hashes expensive to crack. Running it in a worker thread keeps that CPU
    time from freezing the event loop, so other requests keep being served.
    """
    return await to_thread.run_sync(_hasher.hash, password)


async def verify_password(password: str, password_hash: str | None) -> bool:
    """Check a password against a stored hash (or a dummy hash if there is none)."""

    def _verify() -> bool:
        try:
            return _hasher.verify(password_hash or _DUMMY_HASH, password)
        except (VerificationError, InvalidHashError):
            return False

    return await to_thread.run_sync(_verify) and password_hash is not None


@dataclass(frozen=True)
class TokenUser:
    """Who the access token belongs to, read from the token alone."""

    id: int
    name: str


def create_access_token(user_id: int, name: str, settings: Settings) -> str:
    """Create a short-lived signed token saying who the user is."""
    now = datetime.now(UTC)
    claims = {
        "sub": str(user_id),
        "name": name,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_minutes),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str, settings: Settings) -> TokenUser:
    """Check the token's signature and expiry. Raises jwt.InvalidTokenError if bad.

    This is pure CPU work (microseconds) and needs no database query,
    which is the whole reason to use JWTs at scale.
    """
    claims = jwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
        options={"require": ["sub", "exp", "type"]},
    )
    if claims["type"] != "access":
        raise jwt.InvalidTokenError("not an access token")
    return TokenUser(id=int(claims["sub"]), name=str(claims.get("name", "")))


def new_refresh_token() -> str:
    """A long random string. Unlike access tokens, it means nothing by itself."""
    return secrets.token_urlsafe(32)


def hash_refresh_token(token: str) -> str:
    """SHA-256 is enough here: the token is random, so it cannot be guessed."""
    return hashlib.sha256(token.encode()).hexdigest()
