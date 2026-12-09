
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib

import cv2
import streamlit as st

from modules.video_input import get_video_info

from modules.frame_processing import get_frame

from modules.video_transform import (
    resize_frame,
    rotate_frame,
    flip_frame,
    resize_video,
    rotate_video,
    flip_video
)

from modules.video_slicing import slice_video


st.set_page_config(
    page_title="Video Processing Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("Video Processing Studio")

st.subheader(
    "Transformasi Video dan Video Slicing"
)

st.write(
    "Unggah video MP4 untuk mengubah ukuran, "
    "memutar, membalik, atau memotong video."
)


def show_frame(frame, caption):

    rgb = cv2.cvtColor(
        frame,
        cv2.COLOR_BGR2RGB
    )

    st.image(
        rgb,
        caption=caption,
        width="stretch"
    )


def show_comparison(original, result):

    left, right = st.columns(2)

    with left:

        show_frame(
            original,
            "Frame Asli"
        )

        height, width = original.shape[:2]

        st.caption(
            f"Resolusi: {width} × {height}"
        )

    with right:

        show_frame(
            result,
            "Preview Hasil"
        )

        height, width = result.shape[:2]

        st.caption(
            f"Resolusi: {width} × {height}"
        )


def run_processing(function, *args):

    st.session_state.pop(
        "luna_output",
        None
    )

    progress = st.progress(
        0.0,
        text="Memproses frame video..."
    )

    def update_progress(value):

        progress.progress(
            min(1.0, value),
            text=f"Memproses frame: {value:.0%}"
        )

    with st.spinner(
        "Memproses dan menyimpan video..."
    ):

        output_path = function(
            *args,
            progress_callback=update_progress
        )

    progress.progress(
        1.0,
        text="Pemrosesan selesai."
    )

    st.session_state["luna_output"] = (
        output_path
    )


uploaded_file = st.file_uploader(
    "Pilih video MP4",
    type=["mp4"]
)


if uploaded_file is None:

    st.session_state.pop(
        "luna_output",
        None
    )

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
            "luna_video_id"
        ) != video_id:

            st.session_state[
                "luna_video_id"
            ] = video_id

            st.session_state.pop(
                "luna_output",
                None
            )

        with TemporaryDirectory() as temp_dir:

            video_path = (
                Path(temp_dir) / "video_input.mp4"
            )

            video_path.write_bytes(
                video_bytes
            )

            info = get_video_info(video_path)

            st.success(
                "Video berhasil dibuka."
            )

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

            with st.expander(
                "Lihat Video Asli"
            ):

                st.video(video_bytes)

            st.divider()

            fitur = st.selectbox(
                "Pilih fitur pengolahan",
                [
                    "Resize Video",
                    "Rotasi Video",
                    "Flip Video",
                    "Video Slicing"
                ]
            )

            if st.session_state.get(
                "luna_feature"
            ) != fitur:

                st.session_state[
                    "luna_feature"
                ] = fitur

                st.session_state.pop(
                    "luna_output",
                    None
                )

            original_frame = get_frame(
                video_path,
                info["frame_count"] // 2
            )

            if fitur == "Resize Video":

                st.subheader("Resize Video")

                st.write(
                    "Pilih ukuran resolusi video."
                )

                resolution_options = {
                    "426 × 240": (426, 240),
                    "640 × 360": (640, 360),
                    "854 × 480": (854, 480),
                    "1280 × 720": (1280, 720),
                    "1920 × 1080": (1920, 1080)
                }

                selected = st.selectbox(
                    "Resolusi output",
                    list(resolution_options.keys()),
                    index=2
                )

                width, height = (
                    resolution_options[selected]
                )

                st.caption(
                    "Ukuran output menggunakan "
                    "rasio mendekati 16:9. Video "
                    "dengan rasio berbeda dapat "
                    "mengalami perubahan proporsi."
                )

                preview = resize_frame(
                    original_frame,
                    width,
                    height
                )

                show_comparison(
                    original_frame,
                    preview
                )

                if st.button(
                    "Proses dan Simpan Resize",
                    type="primary"
                ):

                    run_processing(
                        resize_video,
                        video_path,
                        width,
                        height
                    )

            elif fitur == "Rotasi Video":

                st.subheader("Rotasi Video")

                angle = st.radio(
                    "Sudut rotasi searah jarum jam",
                    [90, 180, 270],
                    format_func=lambda x: f"{x}°",
                    horizontal=True
                )

                preview = rotate_frame(
                    original_frame,
                    angle
                )

                show_comparison(
                    original_frame,
                    preview
                )

                if st.button(
                    "Proses dan Simpan Rotasi",
                    type="primary"
                ):

                    run_processing(
                        rotate_video,
                        video_path,
                        angle
                    )

            elif fitur == "Flip Video":

                st.subheader("Flip Video")

                direction = st.radio(
                    "Pilih arah flip",
                    ["Horizontal", "Vertikal"],
                    horizontal=True
                )

                if direction == "Horizontal":

                    st.caption(
                        "Membalik video dari kiri "
                        "ke kanan."
                    )

                else:

                    st.caption(
                        "Membalik video dari atas "
                        "ke bawah."
                    )

                preview = flip_frame(
                    original_frame,
                    direction
                )

                show_comparison(
                    original_frame,
                    preview
                )

                if st.button(
                    "Proses dan Simpan Flip",
                    type="primary"
                ):

                    run_processing(
                        flip_video,
                        video_path,
                        direction
                    )

            elif fitur == "Video Slicing":

                st.subheader("Video Slicing")

                duration = info["duration"]

                st.write(
                    "Tentukan waktu mulai dan "
                    "waktu selesai video."
                )

                st.caption(
                    f"Durasi video asli: "
                    f"{duration:.2f} detik"
                )

                left, right = st.columns(2)

                with left:

                    start_time = st.number_input(
                        "Waktu mulai (detik)",
                        min_value=0.0,
                        max_value=float(duration),
                        value=0.0,
                        step=0.1,
                        format="%.2f",
                        key=f"start_{video_id}"
                    )

                with right:

                    end_time = st.number_input(
                        "Waktu selesai (detik)",
                        min_value=0.0,
                        max_value=float(duration),
                        value=min(
                            10.0,
                            float(duration)
                        ),
                        step=0.1,
                        format="%.2f",
                        key=f"end_{video_id}"
                    )

                valid_range = (
                    end_time > start_time
                    and round(
                        end_time * info["fps"]
                    ) > round(
                        start_time * info["fps"]
                    )
                )

                if not valid_range:

                    st.warning(
                        "Waktu selesai harus lebih "
                        "besar daripada waktu mulai "
                        "dan mencakup minimal satu frame."
                    )

                else:

                    st.metric(
                        "Perkiraan durasi hasil",
                        f"{end_time-start_time:.2f} detik"
                    )

                    first_index = min(
                        info["frame_count"] - 1,
                        int(round(
                            start_time * info["fps"]
                        ))
                    )

                    last_index = min(
                        info["frame_count"] - 1,
                        int(round(
                            end_time * info["fps"]
                        )) - 1
                    )

                    first_frame = get_frame(
                        video_path,
                        first_index
                    )

                    last_frame = get_frame(
                        video_path,
                        last_index
                    )

                    col1, col2 = st.columns(2)

                    with col1:

                        show_frame(
                            first_frame,
                            "Frame Awal Potongan"
                        )

                    with col2:

                        show_frame(
                            last_frame,
                            "Frame Akhir Potongan"
                        )

                if st.button(
                    "Potong dan Simpan Video",
                    type="primary",
                    disabled=not valid_range
                ):

                    run_processing(
                        slice_video,
                        video_path,
                        start_time,
                        end_time
                    )

            output_path = st.session_state.get(
                "luna_output"
            )

            if output_path:

                path = Path(output_path)

                if path.is_file():

                    st.divider()

                    st.subheader(
                        "Hasil Pengolahan Video"
                    )

                    st.success(
                        "Video berhasil diproses "
                        "dan disimpan."
                    )

                    st.caption(
                        "Hasil dari proses terakhir "
                        "yang dijalankan."
                    )

                    output_bytes = path.read_bytes()

                    st.video(output_bytes)

                    cap = cv2.VideoCapture(
                        str(path)
                    )

                    try:

                        if not cap.isOpened():

                            raise IOError(
                                "Video hasil tidak "
                                "dapat dibuka."
                            )

                        width = int(cap.get(
                            cv2.CAP_PROP_FRAME_WIDTH
                        ))

                        height = int(cap.get(
                            cv2.CAP_PROP_FRAME_HEIGHT
                        ))

                        fps = cap.get(
                            cv2.CAP_PROP_FPS
                        )

                        count = int(cap.get(
                            cv2.CAP_PROP_FRAME_COUNT
                        ))

                        output_duration = (
                            count / fps
                            if fps > 0 else 0
                        )

                    finally:

                        cap.release()

                    a, b, c, d = st.columns(4)

                    a.metric(
                        "Resolusi Hasil",
                        f"{width} × {height}"
                    )

                    b.metric(
                        "FPS Hasil",
                        f"{fps:.2f}"
                    )

                    c.metric(
                        "Jumlah Frame",
                        count
                    )

                    d.metric(
                        "Durasi Hasil",
                        f"{output_duration:.2f} detik"
                    )

                    st.write(
                        f"Nama file: {path.name}"
                    )

                    st.caption(
                        f"Lokasi penyimpanan: {path}"
                    )

                    st.download_button(
                        label="Unduh Video Hasil",
                        data=output_bytes,
                        file_name=path.name,
                        mime="video/mp4",
                        on_click="ignore"
                    )

    except Exception as error:

        st.error(
            f"Proses gagal: {error}"
        )
