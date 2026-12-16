"""Mengambil satu gambar dari webcam dan menyimpannya sebagai JPG."""

import sys
from datetime import datetime
from pathlib import Path

import cv2

WARMUP_FRAMES = 20  # frame awal dibuang karena kamera masih menyesuaikan cahaya


class CameraError(Exception):
    """Webcam tidak bisa dibuka atau tidak mengirim gambar."""


def _read_frame(camera_index: int):
    backend = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY
    camera = cv2.VideoCapture(camera_index, backend)
    try:
        if not camera.isOpened():
            raise CameraError(f"Webcam index {camera_index} tidak bisa dibuka.")
        frame = None
        for _ in range(WARMUP_FRAMES + 1):
            ok, current = camera.read()
            if ok:
                frame = current
        if frame is None:
            raise CameraError("Webcam terbuka, tetapi tidak mengirim gambar.")
        return frame
    finally:
        camera.release()


def _draw_timestamp(frame, text: str) -> None:
    font = cv2.FONT_HERSHEY_SIMPLEX
    scale = max(frame.shape[1] / 1000, 0.5)
    thickness = max(round(scale * 2), 1)
    (width, height), baseline = cv2.getTextSize(text, font, scale, thickness)
    margin = round(12 * scale)
    bottom = frame.shape[0]
    top = bottom - height - baseline - 2 * margin
    # Kotak hitam di belakang teks putih supaya terbaca di latar apa pun.
    cv2.rectangle(frame, (0, top), (width + 2 * margin, bottom), (0, 0, 0), -1)
    position = (margin, bottom - baseline - margin)
    cv2.putText(frame, text, position, font, scale, (255, 255, 255), thickness, cv2.LINE_AA)


def capture_image(camera_index: int, output_dir: Path, jpeg_quality: int) -> Path:
    frame = _read_frame(camera_index)
    now = datetime.now()
    _draw_timestamp(frame, now.strftime("%Y-%m-%d %H:%M:%S"))

    ok, data = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality])
    if not ok:
        raise CameraError("Gambar gagal diubah ke format JPG.")

    path = output_dir / f"webcam_{now:%Y-%m-%d_%H-%M-%S}.jpg"
    path.write_bytes(data.tobytes())
    return path
