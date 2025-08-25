import os
from .config import settings

# Local storage for dev
class LocalStorage:
    def __init__(self, base_dir: str):
        self.base = os.path.abspath(base_dir)
        os.makedirs(self.base, exist_ok=True)

    def put(self, key: str, data: bytes):
        path = os.path.join(self.base, key)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(data)

    def get(self, key: str) -> bytes:
        path = os.path.join(self.base, key)
        with open(path, "rb") as f:
            return f.read()

    def delete(self, key: str):
        path = os.path.join(self.base, key)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass

storage = LocalStorage(settings.LOCAL_UPLOAD_DIR)
