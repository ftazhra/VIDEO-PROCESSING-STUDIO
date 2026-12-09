
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import mimetypes

import cv2
import streamlit as st

# Modul Ara
from modules.video_input import (
    get_video_info,
    extract_frames,
    save_frames
)

# Modul Putri
from modules.frame_processing import (
    get_frame,
    apply_grayscale,
    adjust_brightness_contrast,
    get_consecutive_frames,
    calculate_frame_difference,
    save_processed_frame
)

# Modul Luna
from modules.video_transform import (
    resize_frame,
    rotate_frame,
    flip_frame,
    resize_video,
    rotate_video,
    flip_video
)

from modules.video_slicing import slice_video

# Modul Yayuy
from modules.video_watermark import (
    apply_watermark,
    watermark_video
)


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"

MENUS = [
    "Beranda",
    "Input dan Informasi Video",
    "Ekstraksi Frame",
    "Pengolahan Frame",
    "Frame Difference",
    "Transformasi Video",
    "Video Slicing",
    "Video Watermark",
    "Galeri Hasil"
]


def load_css():
    css_path = BASE_DIR / "assets" / "style.css"

    if css_path.is_file():
        st.markdown(
            "<style>"
            + css_path.read_text(encoding="utf-8")
            + "</style>",
            unsafe_allow_html=True
        )


def page_heading(title, description):
    st.title(title)
    st.write(description)
    st.divider()


def show_video_info(info):
    a, b, c, d = st.columns(4)

    a.metric(
        "Resolusi",
        f"{info['width']} × {info['height']}"
    )

    b.metric(
        "FPS",
        f"{info['fps']:.2f}"
    )

    c.metric(
        "Jumlah Frame",
        info["frame_count"]
    )

    d.metric(
        "Durasi",
        f"{info['duration']:.2f} detik"
    )


def show_image(frame, caption):

    if len(frame.shape) == 2:
        image = frame
    else:
        image = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

    st.image(
        image,
        caption=caption,
        width="stretch"
    )


def compare_images(original, result):
    left, right = st.columns(2)

    with left:
        show_image(original, "Frame Asli")

    with right:
        show_image(result, "Preview Hasil")


def download_file(path, key):

    path = Path(path)

    mime = mimetypes.guess_type(path.name)[0]

    st.download_button(
        "Unduh Hasil",
        data=path.read_bytes(),
        file_name=path.name,
        mime=mime or "application/octet-stream",
        key=key,
        on_click="ignore"
    )


def image_actions(frame, filename, folder, key):

    left, right = st.columns(2)

    with left:

        if st.button(
            "Simpan Hasil",
            type="primary",
            key=f"save_{key}"
        ):

            path = save_processed_frame(
                frame,
                filename,
                OUTPUT_DIR / folder
            )

            st.success(
                f"Tersimpan: {Path(path).name}"
            )

    with right:

        success, encoded = cv2.imencode(
            ".png",
            frame
        )

        if success:

            st.download_button(
                "Unduh Hasil",
                data=encoded.tobytes(),
                file_name=filename,
                mime="image/png",
                key=f"download_{key}",
                on_click="ignore"
            )


def process_and_save(function, *args, **kwargs):

    st.session_state.pop(
        "main_video_output",
        None
    )

    progress = st.progress(
        0.0,
        text="Memulai pengolahan video..."
    )

    def update_progress(value):

        progress.progress(
            min(1.0, value),
            text=f"Memproses frame: {value:.0%}"
        )

    with st.spinner(
        "Mengolah dan menyimpan video MP4..."
    ):

        result = function(
            *args,
            **kwargs,
            progress_callback=update_progress
        )

    progress.progress(
        1.0,
        text="Pengolahan selesai."
    )

    st.session_state["main_video_output"] = result


def show_video_result():

    output = st.session_state.get(
        "main_video_output"
    )

    if not output:
        return

    path = Path(output)

    if not path.is_file():
        return

    st.divider()

    st.subheader("Hasil Pengolahan Video")

    st.success("Video berhasil diproses dan disimpan.")

    st.caption(
        "Video berikut merupakan hasil proses terakhir."
    )

    st.video(path.read_bytes())

    cap = cv2.VideoCapture(str(path))

    try:

        if not cap.isOpened():
            raise IOError("Video hasil tidak dapat dibuka.")

        fps = cap.get(cv2.CAP_PROP_FPS)
        count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

        info = {
            "width": int(
                cap.get(cv2.CAP_PROP_FRAME_WIDTH)
            ),
            "height": int(
                cap.get(cv2.CAP_PROP_FRAME_HEIGHT)
            ),
            "fps": fps,
            "frame_count": count,
            "duration": count / fps if fps > 0 else 0
        }

    finally:
        cap.release()

    show_video_info(info)

    st.write(f"Nama file: {path.name}")

    download_file(
        path,
        "download_video_result"
    )


# =========================
# BERANDA
# =========================

def navigate_to(page):
    st.session_state["main_navigation"] = page


def render_home():

    st.markdown(
        """
        <div class="hero-section">
            <h1>Video Processing Studio</h1>
            <p>
                Aplikasi pengolahan video digital
                untuk menerapkan berbagai teknik
                pemrosesan multimedia menggunakan
                Python dan OpenCV.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Fitur Aplikasi")

    features = [
        (
            "Input dan Informasi Video",
            "Membuka video MP4 dan menampilkan "
            "resolusi, FPS, jumlah frame, serta durasi."
        ),
        (
            "Ekstraksi Frame",
            "Mengambil tiga frame dari waktu "
            "yang berbeda."
        ),
        (
            "Pengolahan Frame",
            "Menerapkan grayscale, brightness, "
            "dan contrast."
        ),
        (
            "Frame Difference",
            "Menghitung perbedaan intensitas "
            "dua frame berurutan."
        ),
        (
            "Transformasi Video",
            "Mengubah ukuran, memutar, "
            "dan membalik video."
        ),
        (
            "Video Slicing",
            "Memotong video berdasarkan "
            "rentang waktu."
        ),
        (
            "Video Watermark",
            "Menambahkan identitas teks "
            "pada seluruh frame video."
        ),
        (
            "Galeri Hasil",
            "Melihat dan mengunduh file "
            "hasil pengolahan."
        )
    ]

    for index in range(0, len(features), 2):

        columns = st.columns(2)

        for column, feature in zip(
            columns,
            features[index:index + 2]
        ):

            with column:

                with st.container(border=True):

                    st.subheader(feature[0])
                    st.write(feature[1])
                    st.button("Buka " + feature[0], key="home_" + feature[0],
                              on_click=navigate_to, args=(feature[0],), width="stretch")

    st.divider()

    st.subheader("Tim Pengembang")

    members = [
        ("Ara", "Input dan ekstraksi video"),
        ("Putri", "Pengolahan frame"),
        ("Luna", "Transformasi dan slicing"),
        ("Yayuy", "Watermark dan integrasi")
    ]

    for column, member in zip(
        st.columns(4),
        members
    ):

        with column:

            with st.container(border=True):

                st.subheader(member[0])
                st.caption(member[1])

    st.caption(
        "Proyek Akhir Teknik Pengolahan Multimedia"
    )


# =========================
# FITUR ARA
# =========================

def render_video_input(video_path, info):

    page_heading(
        "Input dan Informasi Video",
        "Menampilkan video sumber dan informasi "
        "teknis video digital."
    )

    show_video_info(info)

    st.subheader("Video Asli")

    st.video(
        Path(video_path).read_bytes()
    )


def render_extraction(video_path, info):

    page_heading(
        "Ekstraksi Frame",
        "Mengambil tiga frame pada bagian awal, "
        "tengah, dan akhir video."
    )

    show_video_info(info)

    if st.button(
        "Ekstrak Tiga Frame",
        type="primary"
    ):

        frames = extract_frames(video_path)

        paths = save_frames(
            frames,
            OUTPUT_DIR / "ekstraksi_frame"
        )

        st.session_state["extracted_frames"] = [
            {
                "path": path,
                "frame_number": item["frame_number"],
                "timestamp": item["timestamp"]
            }
            for item, path in zip(frames, paths)
        ]

    results = st.session_state.get(
        "extracted_frames",
        []
    )

    if results:

        st.success(
            "Tiga frame berhasil diekstrak dan disimpan."
        )

        labels = [
            "Awal Video",
            "Tengah Video",
            "Akhir Video"
        ]

        for index, column in enumerate(
            st.columns(3)
        ):

            item = results[index]
            path = Path(item["path"])

            with column:

                if path.is_file():

                    st.image(
                        str(path),
                        caption=labels[index],
                        width="stretch"
                    )

                    st.write(
                        f"Indeks frame: "
                        f"{item['frame_number']}"
                    )

                    st.caption(
                        f"Waktu: "
                        f"{item['timestamp']:.2f} detik"
                    )

                    download_file(
                        path,
                        f"extract_{index}"
                    )


# =========================
# FITUR PUTRI
# =========================

def render_frame_processing(video_path, info):

    page_heading(
        "Pengolahan Frame",
        "Mengolah intensitas warna, kecerahan, "
        "dan kontras frame video."
    )

    frame_number = st.slider(
        "Pilih indeks frame",
        0,
        info["frame_count"] - 1,
        info["frame_count"] // 2,
        key="processing_frame"
    )

    st.caption(
        f"Waktu: {frame_number / info['fps']:.2f} detik"
    )

    frame = get_frame(
        video_path,
        frame_number
    )

    feature = st.radio(
        "Teknik pengolahan",
        [
            "Grayscale",
            "Brightness dan Contrast"
        ],
        horizontal=True
    )

    if feature == "Grayscale":

        result = apply_grayscale(frame)

        filename = "grayscale.png"

    else:

        left, right = st.columns(2)

        with left:

            brightness = st.slider(
                "Brightness",
                -100, 100, 0, 5
            )

        with right:

            contrast = st.slider(
                "Contrast",
                0.5, 2.0, 1.0, 0.1
            )

        result = adjust_brightness_contrast(
            frame,
            brightness,
            contrast
        )

        filename = (
            f"brightness_{brightness}_"
            f"contrast_{contrast:.1f}.png"
        )

    compare_images(frame, result)

    image_actions(
        result,
        filename,
        "pengolahan_frame",
        "processed_frame"
    )


def render_frame_difference(video_path, info):

    page_heading(
        "Frame Difference",
        "Membandingkan dua frame berurutan "
        "untuk melihat perubahan intensitas piksel."
    )

    index = st.slider(
        "Pilih indeks frame pertama",
        0,
        info["frame_count"] - 2,
        min(
            info["frame_count"] // 2,
            info["frame_count"] - 2
        ),
        key="difference_frame"
    )

    frame1, frame2 = get_consecutive_frames(
        video_path,
        index
    )

    result = calculate_frame_difference(
        frame1,
        frame2
    )

    a, b, c = st.columns(3)

    with a:
        show_image(frame1, f"Frame {index}")

    with b:
        show_image(frame2, f"Frame {index + 1}")

    with c:
        show_image(result, "Hasil Perbedaan")

    st.info(
        "Bagian terang menunjukkan perubahan "
        "intensitas piksel. Bagian gelap menunjukkan "
        "sedikit atau tidak ada perubahan."
    )

    if st.button(
        "Simpan Ketiga Gambar",
        type="primary"
    ):

        for image, filename in [
            (frame1, "difference_frame_01.png"),
            (frame2, "difference_frame_02.png"),
            (result, "frame_difference.png")
        ]:

            save_processed_frame(
                image,
                filename,
                OUTPUT_DIR / "frame_difference"
            )

        st.success("Ketiga gambar berhasil disimpan.")

    success, encoded = cv2.imencode(
        ".png",
        result
    )

    if success:

        st.download_button(
            "Unduh Hasil Perbedaan",
            data=encoded.tobytes(),
            file_name="frame_difference.png",
            mime="image/png",
            on_click="ignore"
        )


# =========================
# FITUR LUNA
# =========================

def render_transform(video_path, info):

    page_heading(
        "Transformasi Video",
        "Mengubah resolusi, orientasi, dan "
        "arah tampilan seluruh frame video."
    )

    feature = st.selectbox(
        "Jenis transformasi",
        ["Resize", "Rotasi", "Flip"]
    )

    original = get_frame(
        video_path,
        info["frame_count"] // 2
    )

    if feature == "Resize":

        resolutions = {
            "426 × 240": (426, 240),
            "640 × 360": (640, 360),
            "854 × 480": (854, 480),
            "1280 × 720": (1280, 720),
            "1920 × 1080": (1920, 1080)
        }

        choice = st.selectbox(
            "Resolusi hasil",
            list(resolutions),
            index=2
        )

        width, height = resolutions[choice]

        st.caption(
            "Video dengan rasio aspek berbeda "
            "dapat mengalami perubahan proporsi."
        )

        result = resize_frame(
            original,
            width,
            height
        )

        function = resize_video

        args = (
            video_path,
            width,
            height
        )

    elif feature == "Rotasi":

        angle = st.radio(
            "Sudut rotasi",
            [90, 180, 270],
            format_func=lambda x: f"{x}°",
            horizontal=True
        )

        result = rotate_frame(
            original,
            angle
        )

        function = rotate_video

        args = (video_path, angle)

    else:

        direction = st.radio(
            "Arah flip",
            ["Horizontal", "Vertikal"],
            horizontal=True
        )

        result = flip_frame(
            original,
            direction
        )

        function = flip_video

        args = (video_path, direction)

    compare_images(original, result)

    height, width = result.shape[:2]

    st.caption(
        f"Resolusi preview: {width} × {height}"
    )

    if st.button(
        "Proses dan Simpan Video",
        type="primary"
    ):

        process_and_save(
            function,
            *args
        )

    show_video_result()


def render_slicing(video_path, info):

    page_heading(
        "Video Slicing",
        "Memotong video berdasarkan waktu mulai "
        "dan waktu selesai."
    )

    duration = float(info["duration"])

    st.metric(
        "Durasi Video Asli",
        f"{duration:.2f} detik"
    )

    left, right = st.columns(2)

    with left:

        start = st.number_input(
            "Waktu mulai (detik)",
            min_value=0.0,
            max_value=duration,
            value=0.0,
            step=0.1,
            format="%.2f"
        )

    with right:

        end = st.number_input(
            "Waktu selesai (detik)",
            min_value=0.0,
            max_value=duration,
            value=min(10.0, duration),
            step=0.1,
            format="%.2f"
        )

    start_index = round(
        start * info["fps"]
    )

    end_index = min(
        info["frame_count"],
        round(end * info["fps"])
    )

    valid = (
        end > start
        and end_index > start_index
    )

    if valid:

        st.metric(
            "Perkiraan Durasi Hasil",
            f"{(end_index-start_index)/info['fps']:.2f} detik"
        )

        first = get_frame(
            video_path,
            start_index
        )

        last = get_frame(
            video_path,
            end_index - 1
        )

        a, b = st.columns(2)

        with a:
            show_image(first, "Frame Awal Potongan")

        with b:
            show_image(last, "Frame Akhir Potongan")

    else:

        st.warning(
            "Waktu selesai harus lebih besar "
            "daripada waktu mulai dan mencakup "
            "minimal satu frame."
        )

    if st.button(
        "Potong dan Simpan Video",
        type="primary",
        disabled=not valid
    ):

        process_and_save(
            slice_video,
            video_path,
            start,
            end
        )

    show_video_result()


# =========================
# FITUR YAYUY
# =========================

def render_watermark(video_path, info):

    page_heading(
        "Video Watermark",
        "Menambahkan watermark teks pada seluruh "
        "frame video dengan pengaturan yang fleksibel."
    )

    controls, preview = st.columns([1, 2])

    with controls:

        with st.container(border=True):

            st.subheader("Pengaturan")

            text = st.text_input(
                "Teks watermark",
                value="Video Processing Studio",
                max_chars=80
            )

            position = st.selectbox(
                "Posisi watermark",
                [
                    "Kanan Bawah",
                    "Kiri Bawah",
                    "Kanan Atas",
                    "Kiri Atas",
                    "Tengah"
                ]
            )

            font_scale = st.slider(
                "Ukuran teks",
                0.3, 3.0, 1.0, 0.1
            )

            opacity = st.slider(
                "Opasitas (%)",
                0, 100, 70, 5
            )

            hex_color = st.color_picker(
                "Warna watermark",
                "#FFFFFF"
            )

    # OpenCV menggunakan urutan warna BGR.
    rgb = tuple(
        int(hex_color[i:i + 2], 16)
        for i in (1, 3, 5)
    )

    color = rgb[::-1]

    original = get_frame(
        video_path,
        info["frame_count"] // 2
    )

    valid = False

    with preview:

        st.subheader("Preview Watermark")

        try:

            result = apply_watermark(
                original,
                text=text,
                position=position,
                font_scale=font_scale,
                opacity=opacity / 100,
                color=color
            )

            show_image(
                result,
                "Preview hasil watermark"
            )

            valid = True

        except ValueError as error:

            st.warning(str(error))

            show_image(
                original,
                "Frame asli"
            )

    if st.button(
        "Proses dan Simpan Watermark",
        type="primary",
        disabled=not valid
    ):

        process_and_save(
            watermark_video,
            video_path,
            text=text,
            position=position,
            font_scale=font_scale,
            opacity=opacity / 100,
            color=color
        )

    show_video_result()


def render_gallery():

    page_heading(
        "Galeri Hasil",
        "Melihat dan mengunduh seluruh file "
        "hasil pengolahan video dan frame."
    )

    categories = {
        "Semua Hasil": None,
        "Ekstraksi Frame": "ekstraksi_frame",
        "Pengolahan Frame": "pengolahan_frame",
        "Frame Difference": "frame_difference",
        "Transformasi Video": "transformasi",
        "Video Slicing": "slicing",
        "Video Watermark": "watermark"
    }

    category = st.selectbox(
        "Kategori hasil",
        list(categories)
    )

    folder = categories[category]

    root = (
        OUTPUT_DIR / folder
        if folder else OUTPUT_DIR
    )

    files = sorted(
        [
            path
            for path in root.rglob("*")
            if path.is_file()
            and not path.name.startswith(".")
            and path.suffix.lower() in [
                ".png", ".jpg", ".jpeg", ".mp4"
            ]
        ],
        key=lambda path: path.stat().st_mtime,
        reverse=True
    )

    st.metric("Jumlah File Hasil", len(files))

    if not files:

        st.info(
            "Belum ada hasil pengolahan "
            "pada kategori ini."
        )

        return

    names = [
        str(path.relative_to(OUTPUT_DIR))
        for path in files
    ]

    selected = st.selectbox(
        "Pilih file untuk ditampilkan",
        names
    )

    path = OUTPUT_DIR / selected

    with st.container(border=True):

        st.subheader(path.name)

        st.caption(
            f"Ukuran file: "
            f"{path.stat().st_size / 1024:.2f} KB"
        )

        if path.suffix.lower() == ".mp4":

            st.video(path.read_bytes())

        else:

            st.image(
                str(path),
                width="stretch"
            )

        download_file(
            path,
            "gallery_download"
        )


# =========================
# APLIKASI UTAMA
# =========================

def main(default_page="Beranda"):

    st.set_page_config(
        page_title="Video Processing Studio",
        page_icon="🎬",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    load_css()

    with st.sidebar:

        st.title("Video Processing Studio")

        st.caption(
            "Ruang kerja pengolahan video digital"
        )

        st.divider()

        st.subheader("Video Sumber")

        uploaded = st.file_uploader(
            "Unggah video MP4",
            type=["mp4"],
            key="main_video_upload"
        )

        if uploaded is not None:

            st.success(
                f"File: {uploaded.name}"
            )

        st.divider()

        menu = st.radio(
            "Navigasi",
            MENUS,
            index=MENUS.index(default_page),
            key="main_navigation"
        )

        st.divider()

        st.divider()

        st.caption("Proyek Akhir TPM")

        st.caption(
            "Ara, Putri, Luna, dan Yayuy"
        )

    if uploaded is None:

        for key in [
            "main_video_id",
            "main_video_output",
            "extracted_frames"
        ]:

            st.session_state.pop(key, None)

    else:

        video_bytes = uploaded.getvalue()

        video_id = hashlib.sha256(
            video_bytes
        ).hexdigest()

        if st.session_state.get(
            "main_video_id"
        ) != video_id:

            st.session_state[
                "main_video_id"
            ] = video_id

            st.session_state.pop(
                "main_video_output",
                None
            )

            st.session_state.pop(
                "extracted_frames",
                None
            )

    if st.session_state.get(
        "main_previous_menu"
    ) != menu:

        st.session_state[
            "main_previous_menu"
        ] = menu

        st.session_state.pop(
            "main_video_output",
            None
        )

    if menu == "Beranda":

        render_home()
        return

    if menu == "Galeri Hasil":

        render_gallery()
        return

    if uploaded is None:

        st.title(menu)

        st.info(
            "Silakan unggah video MP4 "
            "melalui sidebar terlebih dahulu."
        )

        return

    handlers = {
        "Input dan Informasi Video": render_video_input,
        "Ekstraksi Frame": render_extraction,
        "Pengolahan Frame": render_frame_processing,
        "Frame Difference": render_frame_difference,
        "Transformasi Video": render_transform,
        "Video Slicing": render_slicing,
        "Video Watermark": render_watermark
    }

    try:

        with TemporaryDirectory() as temp_dir:

            video_path = (
                Path(temp_dir) / "video_input.mp4"
            )

            video_path.write_bytes(
                video_bytes
            )

            info = get_video_info(
                video_path
            )

            handlers[menu](
                video_path,
                info
            )

    except Exception as error:

        st.error(
            f"Proses gagal: {error}"
        )


if __name__ == "__main__":
    main()
