from fastapi import Depends, Request
from fastapi.security import HTTPAuthorizationCredentials
from app.core.security import bearer, get_current_identity


async def current_identity(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer),
):
    return await get_current_identity(request, credentials)
