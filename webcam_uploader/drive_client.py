"""Login ke Google Drive, menyiapkan folder, dan mengunggah gambar."""

import io
import logging
from pathlib import Path

import httplib2
from google.auth.exceptions import GoogleAuthError, RefreshError, TransportError
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaIoBaseUpload

# Akses hanya ke file dan folder yang dibuat oleh program ini.
SCOPES = ["https://www.googleapis.com/auth/drive.file"]
FOLDER_MIME = "application/vnd.google-apps.folder"
RETRIES = 3

# Kesalahan yang boleh dicoba lagi di siklus berikutnya.
UPLOAD_ERRORS = (HttpError, GoogleAuthError, httplib2.HttpLib2Error, OSError)

log = logging.getLogger("webcam_uploader")


def login(credentials_file: Path, token_file: Path) -> Credentials:
    """Memakai token yang tersimpan, atau membuka browser untuk login."""
    if token_file.exists():
        creds = Credentials.from_authorized_user_file(str(token_file), SCOPES)
        if creds.valid:
            return creds
        try:
            creds.refresh(Request())
            token_file.write_text(creds.to_json(), encoding="utf-8")
            return creds
        except TransportError:
            log.warning("Belum ada internet. Gambar disimpan dulu di captures/pending.")
            return creds
        except RefreshError:
            log.warning("Token sudah tidak berlaku. Silakan login ulang di browser.")

    if not credentials_file.exists():
        raise SystemExit(
            f"File {credentials_file} tidak ditemukan.\n"
            "Ikuti bagian 'Pengaturan Google Drive API' di README.md."
        )
    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_file), SCOPES)
    creds = flow.run_local_server(port=0)
    token_file.write_text(creds.to_json(), encoding="utf-8")
    return creds


class DriveClient:
    def __init__(self, creds: Credentials, root_folder_name: str):
        self._service = build("drive", "v3", credentials=creds, cache_discovery=False)
        self._root_folder_name = root_folder_name
        self._folder_ids: dict[tuple[str, str], str] = {}

    def upload(self, path: Path) -> str:
        """Mengunggah gambar ke folder sesuai tanggalnya, lalu mengembalikan link-nya."""
        # Nama file: webcam_YYYY-MM-DD_HH-MM-SS.jpg
        capture_date = path.stem.split("_")[1]
        try:
            root_id = self._get_folder(self._root_folder_name, "root")
            folder_id = self._get_folder(capture_date, root_id)
            # Cegah file ganda kalau koneksi putus tepat setelah unggahan selesai.
            uploaded = self._find(path.name, folder_id) or self._create_file(path, folder_id)
        except HttpError:
            # Folder mungkin dihapus di Drive, jadi cari ulang di percobaan berikutnya.
            self._folder_ids.clear()
            raise
        return uploaded["webViewLink"]

    def _find(self, name: str, parent_id: str, extra: str = "") -> dict | None:
        safe_name = name.replace("\\", "\\\\").replace("'", "\\'")
        query = f"name = '{safe_name}' and '{parent_id}' in parents and trashed = false{extra}"
        result = (
            self._service.files()
            .list(q=query, fields="files(id, webViewLink)", pageSize=1)
            .execute(num_retries=RETRIES)
        )
        return result["files"][0] if result["files"] else None

    def _get_folder(self, name: str, parent_id: str) -> str:
        key = (name, parent_id)
        if key not in self._folder_ids:
            folder = self._find(name, parent_id, f" and mimeType = '{FOLDER_MIME}'")
            if folder is None:
                metadata = {"name": name, "mimeType": FOLDER_MIME, "parents": [parent_id]}
                folder = (
                    self._service.files()
                    .create(body=metadata, fields="id")
                    .execute(num_retries=RETRIES)
                )
            self._folder_ids[key] = folder["id"]
        return self._folder_ids[key]

    def _create_file(self, path: Path, folder_id: str) -> dict:
        # Isi file dibaca ke memori supaya di Windows file bisa langsung dipindahkan.
        media = MediaIoBaseUpload(io.BytesIO(path.read_bytes()), mimetype="image/jpeg")
        metadata = {"name": path.name, "parents": [folder_id]}
        return (
            self._service.files()
            .create(body=metadata, media_body=media, fields="id, webViewLink")
            .execute(num_retries=RETRIES)
        )
