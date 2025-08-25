from fastapi import FastAPI, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse
from sqlalchemy.orm import Session

from .config import settings
from .db import get_db
from .auth import google_login, google_callback, dev_login, logout, require_auth
from .models import User
from .files import router as files_router
from .admin import router as admin_router
from .honey import ensure_user_honey

app = FastAPI(title="LockBox FastAPI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.CORS_ORIGIN],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"ok": True}

# Auth
@app.get("/auth/google")
async def auth_google(request: Request):
    return await google_login(request)

@app.get("/auth/google/callback")
async def auth_google_cb(request: Request, db: Session = Depends(get_db)):
    return await google_callback(request, db)

@app.get("/auth/me")
def me(user: User = Depends(require_auth)):
    return {
        "id": user.id,
        "email": user.email,
        "name": user.name,
        "picture": user.picture,
        "role": user.role.value
    }

@app.post("/auth/logout")
async def do_logout():
    return await logout()

@app.post("/auth/dev-login")
async def do_dev_login(db: Session = Depends(get_db)):
    return await dev_login(db)

# Routers
app.include_router(files_router)
app.include_router(admin_router)
