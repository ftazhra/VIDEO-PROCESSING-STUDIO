
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2
import streamlit as st

from modules.video_input import (
    get_video_info,
    extract_frames,
    save_frames
)


st.set_page_config(
    page_title="Video Processing Studio",
    page_icon="🎬",
    layout="wide"
)

st.title("Video Processing Studio")

st.subheader(
    "Input, Informasi, dan Ekstraksi Video"
)

st.write(
    "Unggah video MP4 untuk melihat informasi "
    "video dan mengambil tiga frame."
)

uploaded_file = st.file_uploader(
    "Pilih video MP4",
    type=["mp4"]
)

if uploaded_file is None:

    st.info(
        "Silakan pilih video MP4 terlebih dahulu."
    )

else:

    try:

        with TemporaryDirectory() as temp_dir:

            video_path = (
                Path(temp_dir) / "video_input.mp4"
            )

            video_path.write_bytes(
                uploaded_file.getvalue()
            )

            info = get_video_info(video_path)

            st.success(
                "Video berhasil dibuka."
            )

            st.subheader("Preview Video Asli")

            st.video(uploaded_file.getvalue())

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

            st.subheader("Ekstraksi Frame")

            if st.button(
                "Ekstrak Tiga Frame",
                type="primary"
            ):

                with st.spinner(
                    "Sedang mengekstrak frame..."
                ):

                    frames = extract_frames(
                        video_path
                    )

                    saved_files = save_frames(
                        frames,
                        "output/ekstraksi_frame"
                    )

                st.success(
                    "Tiga frame berhasil "
                    "diekstrak dan disimpan."
                )

                columns = st.columns(3)

                labels = [
                    "Awal Video",
                    "Tengah Video",
                    "Akhir Video"
                ]

                for index, item in enumerate(frames):

                    rgb_image = cv2.cvtColor(
                        item["image"],
                        cv2.COLOR_BGR2RGB
                    )

                    with columns[index]:

                        st.image(
                            rgb_image,
                            caption=labels[index],
                            use_container_width=True
                        )

                        st.write(
                            f"Indeks frame: "
                            f"{item['frame_number']}"
                        )

                        st.write(
                            f"Waktu: "
                            f"{item['timestamp']:.2f} "
                            f"detik"
                        )

                        path = Path(
                            saved_files[index]
                        )

                        st.download_button(
                            label="Unduh Frame",
                            data=path.read_bytes(),
                            file_name=path.name,
                            mime="image/png",
                            key=f"download_{index}"
                        )

    except Exception as error:

        st.error(
            f"Proses gagal: {error}"
        )
