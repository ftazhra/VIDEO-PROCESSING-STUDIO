
from pathlib import Path

import cv2
import numpy as np

from modules.video_input import (
    open_video,
    get_video_info
)


def get_frame(video_path, frame_number):
    """Mengambil frame berdasarkan indeks."""

    info = get_video_info(video_path)

    if not 0 <= frame_number < info["frame_count"]:
        raise ValueError(
            "Indeks frame berada di luar batas video."
        )

    cap = open_video(video_path)

    try:
        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            frame_number
        )

        success, frame = cap.read()

        if not success:
            raise ValueError(
                "Frame tidak dapat dibaca."
            )

        return frame

    finally:
        cap.release()


def apply_grayscale(frame):
    """Mengubah frame menjadi grayscale."""

    return cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2GRAY
    )


def adjust_brightness_contrast(
    frame,
    brightness=0,
    contrast=1.0
):
    """Mengatur kecerahan dan kontras frame."""

    if not -100 <= brightness <= 100:
        raise ValueError(
            "Brightness harus antara -100 dan 100."
        )

    if not 0.5 <= contrast <= 2.0:
        raise ValueError(
            "Contrast harus antara 0.5 dan 2.0."
        )

    result = (
        contrast * frame.astype(np.float32)
        + brightness
    )

    result = np.clip(result, 0, 255)

    return result.astype(np.uint8)


def get_consecutive_frames(
    video_path,
    frame_number
):
    """Mengambil dua frame yang berurutan."""

    info = get_video_info(video_path)

    if not 0 <= frame_number < info["frame_count"] - 1:
        raise ValueError(
            "Posisi frame tidak valid."
        )

    cap = open_video(video_path)

    try:
        cap.set(
            cv2.CAP_PROP_POS_FRAMES,
            frame_number
        )

        success1, frame1 = cap.read()
        success2, frame2 = cap.read()

        if not success1 or not success2:
            raise ValueError(
                "Gagal membaca dua frame berurutan."
            )

        return frame1, frame2

    finally:
        cap.release()


def calculate_frame_difference(frame1, frame2):
    """Menghitung perbedaan dua frame."""

    if frame1.shape != frame2.shape:
        raise ValueError(
            "Ukuran kedua frame harus sama."
        )

    gray1 = apply_grayscale(frame1)
    gray2 = apply_grayscale(frame2)

    difference = cv2.absdiff(
        gray1,
        gray2
    )

    return difference


def save_processed_frame(
    frame,
    filename,
    output_dir
):
    """Menyimpan gambar tanpa menimpa file lama."""

    folder = Path(output_dir)

    folder.mkdir(
        parents=True,
        exist_ok=True
    )

    filename = Path(filename).name
    path = folder / filename

    stem = path.stem
    suffix = path.suffix

    counter = 1

    while path.exists():
        path = folder / (
            f"{stem}_{counter}{suffix}"
        )
        counter += 1

    success = cv2.imwrite(
        str(path),
        frame
    )

    if not success:
        raise IOError(
            "Gagal menyimpan hasil pengolahan."
        )

    return str(path)
