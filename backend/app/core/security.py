from datetime import UTC, datetime, timedelta
from typing import Any
import secrets
import jwt
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from app.config import settings

bearer = HTTPBearer(auto_error=False)


def create_access_token(subject: str, claims: dict[str, Any] | None = None) -> str:
    now = datetime.now(UTC)
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.jwt_exp_minutes)).timestamp()),
        "iss": "forgepilot-api",
        "jti": secrets.token_urlsafe(12),
    }
    if claims:
        payload.update(claims)
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        return jwt.decode(
            token,
            settings.jwt_secret,
            algorithms=[settings.jwt_algorithm],
            issuer="forgepilot-api",
        )
    except jwt.PyJWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc


async def get_current_identity(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = None,
) -> dict[str, Any]:
    token = request.cookies.get("forgepilot_token")
    if credentials:
        token = credentials.credentials
    if token:
        return decode_access_token(token)
    if settings.demo_mode:
        return {"sub": "demo-user", "login": "demo.engineer", "name": "Demo Engineer", "demo": True}
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
