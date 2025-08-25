# LockBox — FastAPI Backend (Python)

Drop-in Python replacement for the Node backend you used earlier. It implements the same endpoints so your existing React frontend works unchanged.

## Stack
- FastAPI + Uvicorn
- SQLAlchemy (PostgreSQL)
- Authlib (Google OAuth 2.0)
- PyJWT (HTTP-only cookie)
- cryptography (AES-256-GCM + HKDF)
- Local or S3 storage (boto3)

## Run (local dev)

### 1) Create env
```bash
cp .env.example .env
# Fill GOOGLE_* (optional if using Dev Login), JWT_SECRET, MASTER_KEY_BASE64, DATABASE_URL
```

Generate secrets:
```bash
# JWT secret (in PowerShell): python -c "import os; print(os.urandom(64).hex())"
# Master key:                 python -c "import os,base64; print(base64.b64encode(os.urandom(32)).decode())"
```

### 2) Install deps
```bash
pip install -r requirements.txt
```

### 3) Create tables (first run only)
```bash
python -m app.create_db
```

### 4) Start server
```bash
uvicorn app.main:app --host 0.0.0.0 --port 4000 --reload
```

Open `http://localhost:4000/health` → `{ "ok": true }`.

Your React frontend can keep using `VITE_API_BASE=http://localhost:4000`.

## Endpoints (same as Node version)
- `GET /health`
- `GET /auth/google` → `GET /auth/google/callback`
- `GET /auth/me`
- `POST /auth/logout`
- `POST /auth/dev-login` (if ALLOW_DEV_LOGIN=true)
- `GET /api/files` (list non-honey files)
- `POST /api/files` (multipart `files` upload)
- `GET /api/files/:id/download`
- `GET /api/files/_intrusions`
- `GET /api/admin/intrusions` (ADMIN)
- `GET /api/files/_simulate-honey` (testing helper)

## Notes
- Per-user AES-256-GCM key derived via HKDF from MASTER_KEY_BASE64 + (user id + createdAt).
- Payload format matches Node: [version(1)][iv(12)][tag(16)][ciphertext].
- Cookies are HTTP-only, SameSite=Lax; set `NODE_ENV=production` to enable `Secure`.
