
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib

import cv2
import streamlit as st

from modules.video_input import get_video_info

from modules.frame_processing import (
    get_frame,
    apply_grayscale,
    adjust_brightness_contrast,
    get_consecutive_frames,
    calculate_frame_difference,
    save_processed_frame
)


st.set_page_config(
    page_title="Video Processing Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("Video Processing Studio")

st.subheader(
    "Pengolahan Frame dan Frame Difference"
)

st.write(
    "Unggah video MP4 untuk melakukan "
    "pengolahan frame dan membandingkan "
    "dua frame yang berurutan."
)


def show_frame(frame, caption):

    if len(frame.shape) == 2:
        st.image(
            frame,
            caption=caption,
            width="stretch"
        )

    else:
        rgb_frame = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        st.image(
            rgb_frame,
            caption=caption,
            width="stretch"
        )


def download_frame(frame, filename, key):

    success, encoded = cv2.imencode(
        ".png",
        frame
    )

    if success:
        st.download_button(
            label="Unduh Hasil",
            data=encoded.tobytes(),
            file_name=filename,
            mime="image/png",
            key=key,
            on_click="ignore"
        )


uploaded_file = st.file_uploader(
    "Pilih video MP4",
    type=["mp4"]
)


if uploaded_file is None:

    st.info(
        "Silakan unggah video MP4 terlebih dahulu."
    )

else:

    try:

        video_bytes = uploaded_file.getvalue()

        video_id = hashlib.sha256(
            video_bytes
        ).hexdigest()

        if st.session_state.get(
            "putri_video_id"
        ) != video_id:

            st.session_state[
                "putri_video_id"
            ] = video_id

            st.session_state.pop(
                "putri_saved_message",
                None
            )

        with TemporaryDirectory() as temp_dir:

            video_path = (
                Path(temp_dir) / "video_input.mp4"
            )

            video_path.write_bytes(video_bytes)

            info = get_video_info(video_path)

            st.success("Video berhasil dibuka.")

            st.subheader("Informasi Video")

            col1, col2, col3, col4 = st.columns(4)

            col1.metric(
                "Resolusi",
                f"{info['width']} × {info['height']}"
            )

            col2.metric(
                "FPS",
                f"{info['fps']:.2f}"
            )

            col3.metric(
                "Jumlah Frame",
                info["frame_count"]
            )

            col4.metric(
                "Durasi",
                f"{info['duration']:.2f} detik"
            )

            st.divider()

            fitur = st.selectbox(
                "Pilih fitur pengolahan",
                [
                    "Grayscale",
                    "Brightness dan Contrast",
                    "Frame Difference"
                ]
            )

            max_frame = info["frame_count"] - 1

            if fitur == "Frame Difference":
                max_frame -= 1

            frame_number = st.slider(
                "Pilih indeks frame",
                min_value=0,
                max_value=max_frame,
                value=min(
                    max_frame,
                    info["frame_count"] // 2
                ),
                key=f"frame_{video_id}_{fitur}"
            )

            timestamp = (
                frame_number / info["fps"]
            )

            st.caption(
                f"Waktu frame: "
                f"{timestamp:.2f} detik"
            )

            st.divider()

            if fitur == "Grayscale":

                frame = get_frame(
                    video_path,
                    frame_number
                )

                result = apply_grayscale(frame)

                st.subheader("Hasil Grayscale")

                left, right = st.columns(2)

                with left:
                    show_frame(
                        frame,
                        "Frame Asli"
                    )

                with right:
                    show_frame(
                        result,
                        "Hasil Grayscale"
                    )

                if st.button(
                    "Simpan Hasil Grayscale",
                    type="primary"
                ):

                    path = save_processed_frame(
                        result,
                        "grayscale.png",
                        "output/pengolahan_frame"
                    )

                    st.success(
                        f"Hasil tersimpan: {path}"
                    )

                download_frame(
                    result,
                    "grayscale.png",
                    "download_gray"
                )

            elif fitur == "Brightness dan Contrast":

                brightness = st.slider(
                    "Brightness (Kecerahan)",
                    min_value=-100,
                    max_value=100,
                    value=0,
                    step=5
                )

                contrast = st.slider(
                    "Contrast (Kontras)",
                    min_value=0.5,
                    max_value=2.0,
                    value=1.0,
                    step=0.1
                )

                frame = get_frame(
                    video_path,
                    frame_number
                )

                result = adjust_brightness_contrast(
                    frame,
                    brightness,
                    contrast
                )

                st.subheader(
                    "Hasil Brightness dan Contrast"
                )

                left, right = st.columns(2)

                with left:
                    show_frame(
                        frame,
                        "Frame Asli"
                    )

                with right:
                    show_frame(
                        result,
                        "Hasil Pengolahan"
                    )

                st.caption(
                    f"Brightness: {brightness} | "
                    f"Contrast: {contrast:.1f}"
                )

                filename = (
                    f"brightness_{brightness}_"
                    f"contrast_{contrast:.1f}.png"
                )

                if st.button(
                    "Simpan Hasil Pengolahan",
                    type="primary"
                ):

                    path = save_processed_frame(
                        result,
                        filename,
                        "output/pengolahan_frame"
                    )

                    st.success(
                        f"Hasil tersimpan: {path}"
                    )

                download_frame(
                    result,
                    filename,
                    "download_bc"
                )

            elif fitur == "Frame Difference":

                frame1, frame2 = (
                    get_consecutive_frames(
                        video_path,
                        frame_number
                    )
                )

                difference = (
                    calculate_frame_difference(
                        frame1,
                        frame2
                    )
                )

                st.subheader(
                    "Hasil Frame Difference"
                )

                col1, col2, col3 = st.columns(3)

                with col1:
                    show_frame(
                        frame1,
                        f"Frame {frame_number}"
                    )

                with col2:
                    show_frame(
                        frame2,
                        f"Frame {frame_number + 1}"
                    )

                with col3:
                    show_frame(
                        difference,
                        "Hasil Perbedaan"
                    )

                st.info(
                    "Bagian gelap menunjukkan "
                    "sedikit atau tidak ada perubahan. "
                    "Bagian terang menunjukkan "
                    "perubahan intensitas piksel."
                )

                if st.button(
                    "Simpan Hasil Frame Difference",
                    type="primary"
                ):

                    images = [
                        (
                            frame1,
                            "difference_frame_01.png"
                        ),
                        (
                            frame2,
                            "difference_frame_02.png"
                        ),
                        (
                            difference,
                            "frame_difference.png"
                        )
                    ]

                    saved_files = []

                    for image, filename in images:

                        path = save_processed_frame(
                            image,
                            filename,
                            "output/frame_difference"
                        )

                        saved_files.append(path)

                    st.success(
                        "Ketiga gambar berhasil disimpan."
                    )

                    for path in saved_files:
                        st.write(path)

                download_frame(
                    difference,
                    "frame_difference.png",
                    "download_difference"
                )

    except Exception as error:

        st.error(
            f"Proses gagal: {error}"
        )
