from sqlalchemy.orm import Session
from datetime import datetime

from .models import File, User
from .utils import cuid
from .crypto import encrypt_for_user, derive_user_key
from .storage import storage

async def ensure_user_honey(db: Session, user_id: str):
    # how many honey files already exist?
    count = db.query(File).filter(File.userId == user_id, File.isHoney == True).count()
    target = 3
    if count >= target:
        return

    # get user for key derivation
    user = db.get(User, user_id)
    if not user:
        return

    key = derive_user_key(user.id, user.createdAt.isoformat())

    for _ in range(target - count):
        content = (
            "CONFIDENTIAL\n\n"
            "If you can read this, an intrusion has likely occurred.\n"
            f"User: {user_id}\n"
            f"Honey token: {cuid()}\n"
        )
        payload = encrypt_for_user(key, content.encode("utf-8"))
        skey = f"u/{user_id}/honey/{datetime.utcnow().timestamp()}-{cuid()}.bin"
        storage.put(skey, payload)

        rec = File(
            id=cuid(),
            userId=user_id,
            originalName="credentials.txt",
            storageKey=skey,
            mime="text/plain",
            size=len(payload),
            isHoney=True,
        )
        db.add(rec)
        db.commit()
