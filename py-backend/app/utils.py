import os, uuid
from datetime import datetime, timezone

def cuid() -> str:
    # Simple unique id (not strict CUID but fine for demo)
    return uuid.uuid4().hex

def now_iso(dt: datetime | None = None) -> str:
    dt = dt or datetime.now(timezone.utc)
    return dt.replace(tzinfo=timezone.utc).isoformat()
