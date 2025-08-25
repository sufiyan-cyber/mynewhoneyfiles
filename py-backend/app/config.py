import os
from dotenv import load_dotenv
load_dotenv()

def req(name: str, default=None):
    v = os.getenv(name, default)
    if v is None:
        raise RuntimeError(f"Missing env: {name}")
    return v

class Settings:
    PORT = int(os.getenv("PORT", "4000"))
    NODE_ENV = os.getenv("NODE_ENV", "development")
    CORS_ORIGIN = req("CORS_ORIGIN", "http://localhost:5173")
    JWT_SECRET = req("JWT_SECRET")
    GOOGLE_CLIENT_ID = req("GOOGLE_CLIENT_ID")
    GOOGLE_CLIENT_SECRET = req("GOOGLE_CLIENT_SECRET")
    GOOGLE_CALLBACK_URL = req("GOOGLE_CALLBACK_URL")
    ADMIN_EMAILS = [e.strip() for e in os.getenv("ADMIN_EMAILS", "").split(",") if e.strip()]
    MASTER_KEY_BASE64 = req("MASTER_KEY_BASE64")
    STORAGE_DRIVER = os.getenv("STORAGE_DRIVER", "local")
    LOCAL_UPLOAD_DIR = os.getenv("LOCAL_UPLOAD_DIR", "uploads")
    AWS_REGION = os.getenv("AWS_REGION")
    AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
    S3_BUCKET = os.getenv("S3_BUCKET")
    DATABASE_URL = req("DATABASE_URL")
    ALLOW_DEV_LOGIN = os.getenv("ALLOW_DEV_LOGIN", "false").lower() == "true"
    DEV_LOGIN_EMAIL = os.getenv("DEV_LOGIN_EMAIL", "devuser@example.com")

settings = Settings()
