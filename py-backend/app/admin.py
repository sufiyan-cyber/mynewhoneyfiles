from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .auth import require_role
from .models import Role, Intrusion, File, User
from .db import get_db

router = APIRouter(prefix="/api/admin")

@router.get("/intrusions")
def all_intrusions(user=Depends(require_role(Role.ADMIN)), db: Session = Depends(get_db)):
    rows = db.query(Intrusion).order_by(Intrusion.createdAt.desc()).all()
    data = []
    for r in rows:
        f = db.get(File, r.fileId)
        u = db.get(User, r.userId)
        data.append({
            "id": r.id,
            "createdAt": r.createdAt.isoformat(),
            "ip": r.ip,
            "userAgent": r.userAgent,
            "file": {"originalName": f.originalName if f else "unknown"},
            "user": {"email": u.email if u else "unknown"}
        })
    return {"intrusions": data}
