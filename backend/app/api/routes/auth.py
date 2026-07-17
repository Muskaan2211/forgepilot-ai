from __future__ import annotations
import base64
import hashlib
import secrets
from urllib.parse import urlencode
import httpx
from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from fastapi.responses import RedirectResponse
from app.api.deps import current_identity
from app.config import settings
from app.core.security import create_access_token
from app.models.schemas import AuthResponse, DemoLoginRequest

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/demo", response_model=AuthResponse)
async def demo_login(payload: DemoLoginRequest, response: Response) -> AuthResponse:
    if not settings.demo_mode:
        raise HTTPException(status_code=404, detail="Demo login disabled")
    user = {"id": "demo-user", "login": "demo.engineer", "name": payload.display_name, "avatar_url": ""}
    token = create_access_token(user["id"], user)
    response.set_cookie("forgepilot_token", token, httponly=True, samesite="lax", secure=settings.environment == "production", max_age=settings.jwt_exp_minutes * 60)
    return AuthResponse(access_token=token, user=user)


@router.get("/me")
async def me(identity=Depends(current_identity)):
    return {"user": identity}


@router.get("/github/login")
async def github_login() -> RedirectResponse:
    if not settings.github_client_id:
        raise HTTPException(status_code=503, detail="GitHub OAuth is not configured. Add GITHUB_CLIENT_ID and GITHUB_CLIENT_SECRET.")
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).decode().rstrip("=")
    params = urlencode({
        "client_id": settings.github_client_id,
        "redirect_uri": f"{settings.backend_url}/api/v1/auth/github/callback",
        "scope": settings.github_oauth_scope,
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    })
    response = RedirectResponse(f"https://github.com/login/oauth/authorize?{params}")
    response.set_cookie("oauth_state", state, httponly=True, samesite="lax", max_age=600)
    response.set_cookie("oauth_verifier", verifier, httponly=True, samesite="lax", max_age=600)
    return response


@router.get("/github/callback")
async def github_callback(request: Request, code: str, state: str) -> RedirectResponse:
    if state != request.cookies.get("oauth_state"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="OAuth state mismatch")
    verifier = request.cookies.get("oauth_verifier", "")
    async with httpx.AsyncClient(timeout=15) as client:
        token_response = await client.post(
            "https://github.com/login/oauth/access_token",
            headers={"Accept": "application/json"},
            data={
                "client_id": settings.github_client_id,
                "client_secret": settings.github_client_secret,
                "code": code,
                "redirect_uri": f"{settings.backend_url}/api/v1/auth/github/callback",
                "code_verifier": verifier,
            },
        )
        token_payload = token_response.json()
        github_token = token_payload.get("access_token")
        if not github_token:
            raise HTTPException(status_code=400, detail="GitHub token exchange failed")
        user_response = await client.get(
            "https://api.github.com/user",
            headers={"Authorization": f"Bearer {github_token}", "Accept": "application/vnd.github+json"},
        )
        user_response.raise_for_status()
        github_user = user_response.json()
    user = {
        "id": str(github_user["id"]),
        "login": github_user["login"],
        "name": github_user.get("name") or github_user["login"],
        "avatar_url": github_user.get("avatar_url", ""),
    }
    jwt_token = create_access_token(user["id"], user)
    response = RedirectResponse(f"{settings.frontend_url}/?auth=github")
    response.set_cookie("forgepilot_token", jwt_token, httponly=True, samesite="lax", secure=settings.environment == "production", max_age=settings.jwt_exp_minutes * 60)
    response.delete_cookie("oauth_state")
    response.delete_cookie("oauth_verifier")
    return response


@router.post("/logout")
async def logout(response: Response):
    response.delete_cookie("forgepilot_token")
    return {"ok": True}
