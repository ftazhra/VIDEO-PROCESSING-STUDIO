
from pathlib import Path

import cv2


def open_video(video_path):
    """Membuka dan memvalidasi file video MP4."""

    path = Path(video_path)

    if not path.is_file():
        raise FileNotFoundError(
            "File video tidak ditemukan."
        )

    if path.suffix.lower() != ".mp4":
        raise ValueError(
            "File harus berformat MP4."
        )

    cap = cv2.VideoCapture(str(path))

    if not cap.isOpened():
        cap.release()
        raise ValueError(
            "Video tidak dapat dibuka."
        )

    return cap


def get_video_info(video_path):
    """Mengambil informasi dasar video."""

    cap = open_video(video_path)

    try:
        width = int(
            cap.get(cv2.CAP_PROP_FRAME_WIDTH)
        )

        height = int(
            cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
        )

        fps = cap.get(cv2.CAP_PROP_FPS)

        frame_count = int(
            cap.get(cv2.CAP_PROP_FRAME_COUNT)
        )

        if fps <= 0 or frame_count < 3:
            raise ValueError(
                "Informasi video tidak valid "
                "atau jumlah frame kurang dari tiga."
            )

        duration = frame_count / fps

        return {
            "width": width,
            "height": height,
            "fps": fps,
            "frame_count": frame_count,
            "duration": duration
        }

    finally:
        cap.release()


def extract_frames(video_path):
    """Mengambil tiga frame dari waktu berbeda."""

    info = get_video_info(video_path)
    cap = open_video(video_path)

    last_frame = info["frame_count"] - 1

    positions = [
        0,
        last_frame // 2,
        last_frame
    ]

    results = []

    try:
        for position in positions:

            cap.set(
                cv2.CAP_PROP_POS_FRAMES,
                position
            )

            success, frame = cap.read()

            if not success:
                raise ValueError(
                    f"Gagal membaca frame {position}."
                )

            timestamp = position / info["fps"]

            results.append({
                "frame_number": position,
                "timestamp": timestamp,
                "image": frame
            })

        return results

    finally:
        cap.release()


def save_frames(frames, output_dir):
    """Menyimpan hasil ekstraksi sebagai PNG."""

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    saved_files = []

    for index, item in enumerate(frames, start=1):

        filename = f"frame_{index:02d}.png"
        path = folder / filename

        counter = 1

        while path.exists():
            path = folder / (
                f"frame_{index:02d}_{counter}.png"
            )
            counter += 1

        success = cv2.imwrite(
            str(path),
            item["image"]
        )

        if not success:
            raise IOError(
                f"Gagal menyimpan {path.name}."
            )

        saved_files.append(str(path))

    return saved_files