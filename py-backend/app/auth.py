from fastapi import Depends, HTTPException, Request, Response
from fastapi.responses import RedirectResponse
from authlib.integrations.starlette_client import OAuth
from starlette.config import Config as StarletteConfig
import jwt, json
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session
from .config import settings
from .db import get_db
from .models import User, Role
from .utils import cuid
from .honey import ensure_user_honey

star_cfg = StarletteConfig(environ={
    "GOOGLE_CLIENT_ID": settings.GOOGLE_CLIENT_ID,
    "GOOGLE_CLIENT_SECRET": settings.GOOGLE_CLIENT_SECRET,
})
oauth = OAuth(star_cfg)
oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

def sign_jwt(payload: dict) -> str:
    return jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")

def verify_jwt(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=["HS256"])
    except Exception:
        return None

def set_jwt_cookie(resp: Response, uid: str):
    token = sign_jwt({"uid": uid, "exp": datetime.now(timezone.utc) + timedelta(days=7)})
    resp.set_cookie(
        "token", token,
        httponly=True, samesite="lax",
        secure=(settings.NODE_ENV == "production"),
        max_age=7*24*3600, path="/"
    )

async def require_auth(request: Request, db: Session = Depends(get_db)) -> User:
    token = request.cookies.get("token")
    if not token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    payload = verify_jwt(token)
    if not payload or "uid" not in payload:
        raise HTTPException(status_code=401, detail="Unauthorized")
    user = db.get(User, payload["uid"])
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    return user

def require_role(role: Role):
    def _dep(user: User = Depends(require_auth)):
        if user.role != role:
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return _dep

# Routes helpers
async def google_login(request: Request):
    redirect_uri = settings.GOOGLE_CALLBACK_URL
    return await oauth.google.authorize_redirect(request, redirect_uri)

async def google_callback(request: Request, db: Session):
    token = await oauth.google.authorize_access_token(request)
    userinfo = token.get("userinfo")
    if not userinfo:
        raise HTTPException(status_code=401, detail="OAuth failed")
    email = (userinfo.get("email") or "").lower()
    if not email:
        raise HTTPException(status_code=401, detail="OAuth failed")

    user = db.query(User).filter(User.email==email).first()
    is_admin = email in settings.ADMIN_EMAILS
    if not user:
        user = User(
            id=cuid(),
            email=email,
            name=userinfo.get("name"),
            picture=(userinfo.get("picture") or None),
            role=(Role.ADMIN if is_admin else Role.USER),
        )
        db.add(user); db.commit()
    elif is_admin and user.role != Role.ADMIN:
        user.role = Role.ADMIN; db.commit()

    # Ensure honey files exist
    await ensure_user_honey(db, user.id)

    resp = RedirectResponse(url=f"{settings.CORS_ORIGIN}/app")
    set_jwt_cookie(resp, user.id)
    return resp

async def dev_login(db: Session):
    if not settings.ALLOW_DEV_LOGIN:
        raise HTTPException(status_code=403, detail="Dev login disabled")
    email = settings.DEV_LOGIN_EMAIL.lower()
    user = db.query(User).filter(User.email==email).first()
    if not user:
        user = User(id=cuid(), email=email, name="Dev User", role=Role.ADMIN)
        db.add(user); db.commit()
    # Ensure honey files exist
    await ensure_user_honey(db, user.id)
    from fastapi.responses import JSONResponse
    resp = JSONResponse({"ok": True})
    set_jwt_cookie(resp, user.id)
    return resp

async def logout():
    from fastapi.responses import JSONResponse
    resp = JSONResponse({"ok": True})
    resp.delete_cookie("token", path="/")
    return resp
