
import cv2

from modules.file_utils import process_video_frames


def resize_frame(frame, width, height):
    """Mengubah ukuran sebuah frame."""

    if width <= 0 or height <= 0:

        raise ValueError(
            "Lebar dan tinggi harus lebih dari nol."
        )

    old_height, old_width = frame.shape[:2]

    if width < old_width and height < old_height:
        interpolation = cv2.INTER_AREA
    else:
        interpolation = cv2.INTER_LINEAR

    return cv2.resize(
        frame,
        (width, height),
        interpolation=interpolation
    )


def rotate_frame(frame, angle):
    """Memutar frame sesuai sudut yang dipilih."""

    rotations = {
        90: cv2.ROTATE_90_CLOCKWISE,
        180: cv2.ROTATE_180,
        270: cv2.ROTATE_90_COUNTERCLOCKWISE
    }

    if angle not in rotations:

        raise ValueError(
            "Sudut rotasi harus 90, 180, atau 270 derajat."
        )

    return cv2.rotate(
        frame,
        rotations[angle]
    )


def flip_frame(frame, direction):
    """Membalik frame secara horizontal atau vertikal."""

    if direction == "Horizontal":
        flip_code = 1

    elif direction == "Vertikal":
        flip_code = 0

    else:
        raise ValueError(
            "Arah flip tidak valid."
        )

    return cv2.flip(
        frame,
        flip_code
    )


def resize_video(
    video_path,
    width,
    height,
    progress_callback=None
):
    """Mengubah resolusi seluruh video."""

    return process_video_frames(
        video_path=video_path,
        output_dir="output/transformasi",
        filename=f"resize_{width}x{height}.mp4",
        transform=lambda frame: resize_frame(
            frame,
            width,
            height
        ),
        progress_callback=progress_callback
    )


def rotate_video(
    video_path,
    angle,
    progress_callback=None
):
    """Memutar seluruh frame video."""

    return process_video_frames(
        video_path=video_path,
        output_dir="output/transformasi",
        filename=f"rotasi_{angle}.mp4",
        transform=lambda frame: rotate_frame(
            frame,
            angle
        ),
        progress_callback=progress_callback
    )


def flip_video(
    video_path,
    direction,
    progress_callback=None
):
    """Membalik seluruh frame video."""

    return process_video_frames(
        video_path=video_path,
        output_dir="output/transformasi",
        filename=f"flip_{direction.lower()}.mp4",
        transform=lambda frame: flip_frame(
            frame,
            direction
        ),
        progress_callback=progress_callback
    )
