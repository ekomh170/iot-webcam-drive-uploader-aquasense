"""Mengambil gambar webcam setiap 5 menit dan mengunggahnya ke Google Drive."""

import argparse
import sys
import time
from datetime import datetime, timedelta

from webcam_uploader import config as cfg
from webcam_uploader.camera import CameraError, capture_image
from webcam_uploader.drive_client import UPLOAD_ERRORS, DriveClient, login
from webcam_uploader.logger import setup_logger


def upload_pending(drive, log) -> bool:
    """Mengunggah semua gambar di folder pending, termasuk sisa yang gagal sebelumnya."""
    for path in sorted(cfg.PENDING_DIR.glob("webcam_*.jpg")):
        try:
            link = drive.upload(path)
            path.replace(cfg.UPLOADED_DIR / path.name)
        except UPLOAD_ERRORS as error:
            log.error("Gagal unggah %s, dicoba lagi nanti: %s", path.name, error)
            return False
        log.info("Terunggah ke Google Drive: %s (%s)", path.name, link)
    return True


def run_cycle(config, drive, log) -> bool:
    """Satu siklus: ambil gambar, lalu unggah. Kesalahan dicatat, program tetap jalan."""
    captured = False
    try:
        path = capture_image(config.camera_index, cfg.PENDING_DIR, config.jpeg_quality)
        log.info("Gambar diambil: %s (%.0f KB)", path.name, path.stat().st_size / 1024)
        captured = True
    except (CameraError, OSError) as error:
        log.error("Gagal mengambil gambar: %s", error)
    uploaded = upload_pending(drive, log)
    return captured and uploaded


def run_forever(config, drive, log) -> None:
    """Jadwal dihitung dari waktu mulai supaya jarak antargambar tidak bergeser."""
    interval = config.interval_seconds
    start = time.monotonic()
    while True:
        run_cycle(config, drive, log)
        elapsed = time.monotonic() - start
        wait = interval - elapsed % interval
        next_time = datetime.now() + timedelta(seconds=wait)
        log.info("Pengambilan berikutnya: %s", next_time.strftime("%H:%M:%S"))
        time.sleep(wait)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--once", action="store_true", help="ambil dan unggah 1 gambar, lalu selesai")
    args = parser.parse_args()

    config = cfg.load_config()
    log = setup_logger(cfg.LOG_FILE)
    drive = DriveClient(login(cfg.CREDENTIALS_FILE, cfg.TOKEN_FILE), config.drive_folder_name)

    if args.once:
        return 0 if run_cycle(config, drive, log) else 1

    log.info("Program dimulai, interval %d detik. Tekan Ctrl+C untuk berhenti.", config.interval_seconds)
    try:
        run_forever(config, drive, log)
    except KeyboardInterrupt:
        log.info("Program dihentikan.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
