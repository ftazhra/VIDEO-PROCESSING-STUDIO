# Video Processing Studio

Proyek Akhir Mata Kuliah Teknik Pengolahan Multimedia

Jurusan Pendidikan Komputer  
Fakultas Keguruan dan Ilmu Pendidikan  
Universitas Lambung Mangkurat

## Deskripsi Proyek

Video Processing Studio merupakan aplikasi pengolahan video digital berbasis Python dan OpenCV dengan antarmuka Streamlit. Aplikasi dikembangkan untuk menerapkan teknik dasar pengolahan video digital menggunakan file video berformat MP4.

## Anggota dan Pembagian Tugas

| Anggota | Tanggung Jawab |
|---|---|
| Ara | Input video, informasi video, dan ekstraksi frame |
| Putri | Grayscale, brightness, contrast, dan frame difference |
| Luna | Transformasi video dan video slicing |
| Yayuy | Watermark, penyimpanan hasil, dan antarmuka aplikasi |

## Teknologi

- Python 3.12
- OpenCV
- Streamlit
- NumPy
- imageio-ffmpeg (konversi MP4 H.264)
- Git dan GitHub

## Fitur Aplikasi

1. Input video MP4
2. Informasi video
3. Ekstraksi frame
4. Pengolahan frame
5. Frame difference
6. Transformasi video
7. Video slicing
8. Video watermark
9. Penyimpanan hasil pengolahan

## Instalasi

Buat virtual environment:

`python -m venv .venv`

Aktifkan virtual environment pada Windows PowerShell:

`.\.venv\Scripts\Activate.ps1`

Instal library:

`python -m pip install -r requirements.txt`

## Menjalankan Pengujian Fitur Ara

`python -m streamlit run test_ara.py`

## Menjalankan Aplikasi Utama

Setelah seluruh fitur selesai diintegrasikan:

`python -m streamlit run app.py`

## Ketentuan Pengembangan

- Seluruh anggota menggunakan satu video input yang sama.
- Setiap anggota mengerjakan fitur pada branch masing-masing.
- Hasil pengolahan disimpan sebagai file baru tanpa menimpa video asli.
- Seluruh fitur diuji sebelum digabungkan ke branch utama.

## Status Pengembangan

Seluruh modul telah diintegrasikan ke aplikasi utama. Pengujian integrasi pada antarmuka perlu dilakukan sebelum pengumpulan.
