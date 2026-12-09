
import cv2

from modules.file_utils import process_video_frames


def apply_watermark(
    frame,
    text="Video Processing Studio",
    position="Kanan Bawah",
    font_scale=1.0,
    opacity=0.7,
    color=(255, 255, 255)
):
    """Menambahkan watermark teks pada frame."""

    text = text.strip()

    if not text:
        raise ValueError("Teks watermark tidak boleh kosong.")

    if not 0.0 <= opacity <= 1.0:
        raise ValueError("Transparansi tidak valid.")

    if font_scale <= 0:
        raise ValueError("Ukuran teks tidak valid.")

    height, width = frame.shape[:2]

    font = cv2.FONT_HERSHEY_SIMPLEX
    thickness = max(1, round(font_scale * 2))
    margin = max(8, int(min(width, height) * 0.03))

    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, thickness
    )

    if (
        text_width + 2 * margin > width
        or text_height + baseline + 2 * margin > height
    ):
        raise ValueError(
            "Teks terlalu besar untuk ukuran video. "
            "Kurangi ukuran atau panjang teks."
        )

    positions = {
        "Kiri Atas": (
            margin,
            margin + text_height
        ),
        "Kanan Atas": (
            width - text_width - margin,
            margin + text_height
        ),
        "Kiri Bawah": (
            margin,
            height - margin - baseline
        ),
        "Kanan Bawah": (
            width - text_width - margin,
            height - margin - baseline
        ),
        "Tengah": (
            (width - text_width) // 2,
            (height + text_height) // 2
        )
    }

    if position not in positions:
        raise ValueError("Posisi watermark tidak valid.")

    x, y = positions[position]

    overlay = frame.copy()

    # Garis tepi agar teks tetap terbaca.
    cv2.putText(
        overlay,
        text,
        (x, y),
        font,
        font_scale,
        (0, 0, 0),
        thickness + 2,
        cv2.LINE_AA
    )

    cv2.putText(
        overlay,
        text,
        (x, y),
        font,
        font_scale,
        color,
        thickness,
        cv2.LINE_AA
    )

    result = cv2.addWeighted(
        overlay,
        opacity,
        frame,
        1.0 - opacity,
        0
    )

    return result


def watermark_video(
    video_path,
    text="Video Processing Studio",
    position="Kanan Bawah",
    font_scale=1.0,
    opacity=0.7,
    color=(255, 255, 255),
    progress_callback=None
):
    """Menambahkan watermark pada seluruh frame video."""

    return process_video_frames(
        video_path=video_path,
        output_dir="output/watermark",
        filename="video_watermark.mp4",
        transform=lambda frame: apply_watermark(
            frame,
            text=text,
            position=position,
            font_scale=font_scale,
            opacity=opacity,
            color=color
        ),
        progress_callback=progress_callback
    )
