from fastapi import APIRouter, Depends, UploadFile, HTTPException, Request
from fastapi.responses import StreamingResponse, JSONResponse
from sqlalchemy.orm import Session
from typing import List
import io, mimetypes

from .auth import require_auth
from .db import get_db
from .models import File, Intrusion, User
from .crypto import encrypt_for_user, decrypt_for_user, derive_user_key
from .storage import storage
from .utils import cuid
from datetime import datetime

router = APIRouter(prefix="/api/files")

@router.get("")
def list_files(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    rows = db.query(File).filter(File.userId==user.id, File.isHoney==False).order_by(File.createdAt.desc()).all()
    files = [{
        "id": r.id, "originalName": r.originalName, "mime": r.mime,
        "size": r.size, "createdAt": r.createdAt.isoformat()
    } for r in rows]
    return {"files": files}

@router.post("")
async def upload_files(files: List[UploadFile], user: User = Depends(require_auth), db: Session = Depends(get_db)):
    # Key derivation
    key = derive_user_key(user.id, user.createdAt.isoformat())
    saved = []
    for up in files:
        data = await up.read()
        payload = encrypt_for_user(key, data)
        skey = f"u/{user.id}/data/{datetime.utcnow().timestamp()}-{cuid()}.bin"
        storage.put(skey, payload)
        rec = File(
            id=cuid(), userId=user.id, originalName=up.filename or "file.bin",
            storageKey=skey, mime=up.content_type or "application/octet-stream",
            size=len(payload), isHoney=False
        )
        db.add(rec); db.commit()
        saved.append({
            "id": rec.id, "originalName": rec.originalName, "mime": rec.mime,
            "size": rec.size, "createdAt": rec.createdAt.isoformat()
        })
    return {"files": saved}

@router.get("/_intrusions")
def list_intrusions(user: User = Depends(require_auth), db: Session = Depends(get_db)):
    rows = db.query(Intrusion).filter(Intrusion.userId==user.id).order_by(Intrusion.createdAt.desc()).all()
    data = [{
        "id": r.id, "createdAt": r.createdAt.isoformat(), "ip": r.ip, "userAgent": r.userAgent,
        "file": {"originalName": db.get(File, r.fileId).originalName if r.fileId else "unknown"}
    } for r in rows]
    return {"intrusions": data}

@router.get("/{file_id}/download")
def download_file(file_id: str, request: Request, user: User = Depends(require_auth), db: Session = Depends(get_db)):
    rec = db.get(File, file_id)
    if not rec or rec.userId != user.id:
        raise HTTPException(status_code=404, detail="Not found")

    # Log intrusion if honey file
    if rec.isHoney:
        intr = Intrusion(id=cuid(), userId=user.id, fileId=rec.id, ip=request.client.host if request.client else None, userAgent=request.headers.get("user-agent"))
        db.add(intr); db.commit()

    payload = storage.get(rec.storageKey)
    key = derive_user_key(user.id, user.createdAt.isoformat())
    try:
        pt = decrypt_for_user(key, payload)
    except Exception:
        intr = Intrusion(id=cuid(), userId=user.id, fileId=rec.id, ip=request.client.host if request.client else None, userAgent=request.headers.get("user-agent"))
        db.add(intr); db.commit()
        raise HTTPException(status_code=500, detail="Decryption failed")

    mime = rec.mime or "application/octet-stream"
    filename = rec.originalName
    return StreamingResponse(io.BytesIO(pt), media_type=mime, headers={
        "Content-Disposition": f'attachment; filename="{filename}"'
    })

# Quick simulate endpoint (like in Node)
@router.get("/_simulate-honey")
def simulate_honey(user: User = Depends(require_auth), db: Session = Depends(get_db), request: Request = None):
    # find any honey file
    honey = db.query(File).filter(File.userId==user.id, File.isHoney==True).first()
    if not honey:
        return JSONResponse({"error": "No honey file"}, status_code=500)
    intr = Intrusion(id=cuid(), userId=user.id, fileId=honey.id, ip=request.client.host if request and request.client else None, userAgent=request.headers.get("user-agent") if request else None)
    db.add(intr); db.commit()
    return {"ok": True, "fileId": honey.id}
