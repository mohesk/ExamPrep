import secrets
from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, Response, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt

from app.config import get_settings

settings = get_settings()

# auto_error=False so we can raise our own 401 with a consistent shape.
_bearer = HTTPBearer(auto_error=False)

SUBJECT = "owner"  # single-user app — the only principal


def create_token() -> str:
    """Mint a JWT with a fresh expiry `jwt_expiry_days` from now."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": SUBJECT,
        "iat": now,
        "exp": now + timedelta(days=settings.jwt_expiry_days),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def verify_password(candidate: str) -> bool:
    """Constant-time comparison against the configured password."""
    return secrets.compare_digest(candidate, settings.app_password)


def require_auth(
    response: Response,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer),
) -> str:
    """Validate the bearer token and slide its expiry.

    On every authenticated request a fresh token (renewed 7-day expiry) is
    minted and returned via the `X-Refresh-Token` header, so the session only
    lapses after 7 days of inactivity — not 7 days from login.
    """
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        jwt.decode(
            credentials.credentials,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
        )
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Slide the expiry: hand back a freshly-minted token.
    response.headers["X-Refresh-Token"] = create_token()
    return SUBJECT
