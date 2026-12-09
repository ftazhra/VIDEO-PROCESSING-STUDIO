
import math

from modules.video_input import get_video_info
from modules.file_utils import process_video_frames


def slice_video(
    video_path,
    start_time,
    end_time,
    progress_callback=None
):
    """Memotong video berdasarkan waktu."""

    info = get_video_info(video_path)

    fps = info["fps"]
    duration = info["duration"]
    frame_count = info["frame_count"]

    if not (
        math.isfinite(start_time)
        and math.isfinite(end_time)
    ):

        raise ValueError(
            "Waktu pemotongan tidak valid."
        )

    if start_time < 0:

        raise ValueError(
            "Waktu mulai tidak boleh negatif."
        )

    if end_time <= start_time:

        raise ValueError(
            "Waktu selesai harus lebih besar "
            "daripada waktu mulai."
        )

    if end_time > duration:

        raise ValueError(
            "Waktu selesai melebihi durasi video."
        )

    start_frame = int(
        round(start_time * fps)
    )

    end_frame = min(
        frame_count,
        int(round(end_time * fps))
    )

    if start_frame >= end_frame:

        raise ValueError(
            "Rentang pemotongan terlalu pendek."
        )

    filename = (
        f"slicing_{start_time:.2f}s_"
        f"{end_time:.2f}s.mp4"
    )

    return process_video_frames(
        video_path=video_path,
        output_dir="output/slicing",
        filename=filename,
        transform=lambda frame: frame,
        start_frame=start_frame,
        end_frame=end_frame,
        progress_callback=progress_callback
    )
