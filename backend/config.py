"""应用配置"""

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent  # python-practice/
DATA_DIR = BASE_DIR / "data" / "chapters"

CORS_ORIGINS = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]
