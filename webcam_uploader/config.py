"""Membaca konfigurasi dari file .env."""

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

PENDING_DIR = BASE_DIR / "captures" / "pending"
UPLOADED_DIR = BASE_DIR / "captures" / "uploaded"
CREDENTIALS_FILE = BASE_DIR / "credentials" / "credentials.json"
TOKEN_FILE = BASE_DIR / "credentials" / "token.json"
LOG_FILE = BASE_DIR / "logs" / "app.log"


@dataclass(frozen=True)
class Config:
    camera_index: int
    interval_seconds: int
    drive_folder_name: str
    jpeg_quality: int


def _read_int(name: str, default: int, minimum: int, maximum: int) -> int:
    raw = os.getenv(name) or str(default)
    try:
        value = int(raw)
    except ValueError:
        raise SystemExit(f"{name} di .env harus berupa angka bulat, bukan '{raw}'.")
    if not minimum <= value <= maximum:
        raise SystemExit(f"{name} di .env harus antara {minimum} dan {maximum}.")
    return value


def load_config() -> Config:
    load_dotenv(BASE_DIR / ".env")
    for folder in (PENDING_DIR, UPLOADED_DIR, LOG_FILE.parent, TOKEN_FILE.parent):
        folder.mkdir(parents=True, exist_ok=True)
    return Config(
        camera_index=_read_int("CAMERA_INDEX", 0, 0, 99),
        interval_seconds=_read_int("INTERVAL_SECONDS", 300, 5, 86400),
        drive_folder_name=os.getenv("DRIVE_FOLDER_NAME") or "IoT-Webcam-Captures",
        jpeg_quality=_read_int("JPEG_QUALITY", 90, 1, 100),
    )
