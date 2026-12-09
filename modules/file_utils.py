
from pathlib import Path
from tempfile import TemporaryDirectory
from uuid import uuid4

import subprocess
import cv2
import imageio_ffmpeg


def get_unique_path(output_dir, filename):
    """Membuat nama file tanpa menimpa file lama."""

    folder = Path(output_dir)
    folder.mkdir(parents=True, exist_ok=True)

    path = folder / Path(filename).name

    stem = path.stem
    suffix = path.suffix

    counter = 1

    while path.exists():
        path = folder / f"{stem}_{counter}{suffix}"
        counter += 1

    return path


def create_video_writer(path, fps, width, height):
    """Membuat objek penyimpanan video OpenCV."""

    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    writer = cv2.VideoWriter(
        str(path),
        fourcc,
        fps,
        (width, height)
    )

    if not writer.isOpened():
        writer.release()

        raise IOError(
            "Gagal membuat file video output."
        )

    return writer


def convert_to_browser_mp4(
    input_path,
    output_path,
    audio_source=None,
    audio_start=0
):
    """Mengonversi video menjadi MP4 H.264."""

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()

    output_path = Path(output_path)

    temp_output = output_path.with_name(
        f".temp_{uuid4().hex}.mp4"
    )

    command = [
        ffmpeg,
        "-y",
        "-i", str(input_path)
    ]

    if audio_source is not None:

        command.extend([
            "-ss", str(audio_start),
            "-i", str(audio_source),
            "-map", "0:v:0",
            "-map", "1:a:0?",
            "-c:a", "aac",
            "-b:a", "128k"
        ])

    else:

        command.extend([
            "-map", "0:v:0",
            "-an"
        ])

    command.extend([
        "-c:v", "libx264",
        "-pix_fmt", "yuv420p",
        "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2",
        "-preset", "fast",
        "-crf", "23",
        "-movflags", "+faststart"
    ])

    if audio_source is not None:

        cap = cv2.VideoCapture(str(input_path))

        try:
            fps = cap.get(cv2.CAP_PROP_FPS)
            count = cap.get(cv2.CAP_PROP_FRAME_COUNT)

            if fps > 0 and count > 0:
                command.extend([
                    "-t", str(count / fps)
                ])

        finally:
            cap.release()

    command.append(str(temp_output))

    try:

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace"
        )

        if result.returncode != 0:

            raise RuntimeError(
                "Konversi video gagal: "
                + result.stderr[-1000:]
            )

        if not temp_output.is_file():
            raise IOError(
                "File hasil konversi tidak ditemukan."
            )

        temp_output.rename(output_path)

        return str(output_path)

    finally:

        if temp_output.exists():
            temp_output.unlink()


def process_video_frames(
    video_path,
    output_dir,
    filename,
    transform,
    start_frame=0,
    end_frame=None,
    progress_callback=None
):
    """Memproses dan menyimpan rangkaian frame video."""

    from modules.video_input import (
        open_video,
        get_video_info
    )

    info = get_video_info(video_path)

    fps = info["fps"]
    frame_count = info["frame_count"]

    if end_frame is None:
        end_frame = frame_count

    if not 0 <= start_frame < end_frame <= frame_count:
        raise ValueError(
            "Rentang frame tidak valid."
        )

    output_path = get_unique_path(
        output_dir,
        filename
    )

    total_frames = end_frame - start_frame

    with TemporaryDirectory() as temp_dir:

        temp_path = (
            Path(temp_dir) / "processed.mp4"
        )

        cap = open_video(video_path)
        writer = None
        processed_count = 0

        try:

            cap.set(
                cv2.CAP_PROP_POS_FRAMES,
                start_frame
            )

            for index in range(total_frames):

                success, frame = cap.read()

                if not success:
                    raise IOError(
                        "Gagal membaca frame video "
                        f"ke-{start_frame + index}."
                    )

                result = transform(frame)

                if len(result.shape) == 2:

                    result = cv2.cvtColor(
                        result,
                        cv2.COLOR_GRAY2BGR
                    )

                height, width = result.shape[:2]

                # Ukuran genap diperlukan oleh codec video.
                if width % 2 or height % 2:

                    result = cv2.copyMakeBorder(
                        result,
                        0,
                        height % 2,
                        0,
                        width % 2,
                        cv2.BORDER_CONSTANT,
                        value=(0, 0, 0)
                    )

                    height, width = result.shape[:2]

                if writer is None:

                    writer = create_video_writer(
                        temp_path,
                        fps,
                        width,
                        height
                    )

                    expected_size = (width, height)

                elif (width, height) != expected_size:

                    raise ValueError(
                        "Ukuran frame hasil tidak konsisten."
                    )

                writer.write(result)

                processed_count += 1

                if progress_callback is not None:

                    progress_callback(
                        processed_count / total_frames
                    )

        finally:

            cap.release()

            if writer is not None:
                writer.release()

        if processed_count == 0:
            raise ValueError(
                "Tidak ada frame yang berhasil diproses."
            )

        return convert_to_browser_mp4(
            temp_path,
            output_path,
            audio_source=video_path,
            audio_start=start_frame / fps
        )
