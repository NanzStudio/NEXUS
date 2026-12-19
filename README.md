<div align="center">

# NEXUS v1.2.4
### Cross-Platform AI Terminal Co-Pilot & System Automation Suite

[![Version](https://img.shields.io/badge/Version-1.0.0-00FFFF?style=for-the-badge)](https://github.com/NanzStudio/NEXUS)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux%20%7C%20macOS-FFFFFF?style=for-the-badge)](https://github.com/NanzStudio/NEXUS)
[![Python](https://img.shields.io/badge/Python-3.9%2B-00FFFF?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-FFFFFF?style=for-the-badge)](LICENSE)
[![Author](https://img.shields.io/badge/Github-NanzStudio-00FFFF?style=for-the-badge&logo=github)](https://github.com/NanzStudio)

**NEXUS** adalah asisten terminal cerdas berbasis AI yang ringan dan modular, dirancang untuk mengontrol perangkat keras (*hardware*), mengelola sistem operasi (*software*), mengunduh media, serta melakukan *auto-debugging* langsung melalui bahasa alami tanpa format perintah yang kaku.

</div>

---

## Daftar Isi
- [Keunggulan Utama](#keunggulan-utama)
- [Arsitektur & Struktur Proyek](#arsitektur--struktur-proyek)
- [Spesifikasi Dependensi & Estimasi Ukuran](#spesifikasi-dependensi--estimasi-ukuran)
- [Daftar Kemampuan (64+ Fitur)](#daftar-kemampuan-64-fitur)
- [Panduan Instalasi Step-by-Step](#panduan-instalasi-step-by-step)
- [Konfigurasi Awal & Penggunaan](#konfigurasi-awal--penggunaan)
- [Troubleshooting & Pemecahan Masalah](#troubleshooting--pemecahan-masalah)
- [Syarat & Ketentuan Penggunaan](#syarat--ketentuan-penggunaan)
- [Kredit & Lisensi](#kredit--lisensi)

---

## Keunggulan Utama

- **Interaksi Bahasa Alami (Zero Rigid Commands):** Cukup ketik perintah seperti mengobrol biasa (contoh: *"Nyalain senter"*, *"Cek sisa baterai"*, *"Unduh video dari tautan ini"*, atau *"Cek info sistem lengkap"*).
- **Optimasi Perangkat RAM Rendah:** Dirancang agar tetap berjalan ringan dan stabil pada perangkat dengan kapasitas RAM terbatas (seperti perangkat Android RAM 2 GB) maupun komputer desktop.
- **First-Time Setup Wizard & Kustomisasi Tema:** Dilengkapi antarmuka pengaturan awal yang ramah pengguna dengan menu pemilih 7 warna aksen interaktif menggunakan tombol panah dan `Enter`.
- **Sistem Memori Dua Kategori:** Memisahkan **Memori Inti** (identitas pengguna, OS, preferensi penting yang dipelajari secara mandiri) dengan **Riwayat Obrolan** harian.
- **Pemisahan Fitur Root & Non-Root:** Mendeteksi status hak akses perangkat secara otomatis dan memberikan penjelasan informatif apabila fitur khusus *superuser* dipanggil pada perangkat non-root.
- **Smart Loop Detector & Auto-Fallback API:** Mencegah pengulangan eksekusi perintah tanpa henti secara otomatis serta mengalihkan jalur model AI saat terjadi lonjakan trafik server (`HTTP 503`/`429`).
- **Auto-Update Terintegrasi:** Memeriksa pembaruan versi terbaru langsung dari repositori GitHub tanpa menghapus data konfigurasi maupun memori lokal pengguna.

---

## Arsitektur & Struktur Proyek

```text
NEXUS/
├── .gitignore          # Perlindungan privasi: mengecualikan API Key, memori & unduhan
├── install.sh          # Skrip instalasi otomatis untuk Termux, Linux, dan macOS
├── LICENSE             # Dokumen lisensi open-source MIT
├── nexus.py            # Mesin utama, Setup Wizard, UI router, dan AI orchestration
├── README.md           # Dokumentasi resmi proyek
├── requirements.txt    # Daftar pustaka Python yang diperlukan
├── version.json        # Penanda versi rilis untuk sistem pembaruan otomatis
└── modules/
    ├── __init__.py     # Inisialisasi paket modul
    ├── hardware.py     # Modul kontrol sensor & perangkat keras lintas OS (32+ aksi)
    ├── software.py     # Modul manajemen sistem, aplikasi, file & jaringan (32+ aksi)
    └── ui.py           # Mesin tema warna dinamis, pembersih Markdown, dan banner CLI
```

---

## Spesifikasi Dependensi & Estimasi Ukuran

Sebelum melakukan instalasi, berikut rincian komponen paket sistem (`pkg`/`apt`/`brew`) dan pustaka Python (`pip`) beserta estimasi ruang penyimpanan yang dibutuhkan *(ukuran bersifat estimasi dan dapat bervariasi tergantung arsitektur CPU)*:

### 1. Paket Sistem (`pkg` / `apt` / `brew`)
| Nama Paket | Fungsi Utama dalam NEXUS | Estimasi Ukuran |
| :--- | :--- | :---: |
| `python` (3.9+) | Interpreter utama untuk menjalankan seluruh modul NEXUS | ~45 – 65 MB |
| `ffmpeg` | Penggabungan aliran video dan ekstraksi audio MP3 pada downloader | ~55 – 85 MB |
| `termux-api` | Jembatan akses sensor & hardware Android *(khusus pengguna Termux)* | ~3 – 5 MB |
| `git` | Sinkronisasi repositori dan mekanisme `update` otomatis | ~15 – 25 MB |
| `curl` | Utilitas transfer data dan verifikasi konektivitas jaringan | ~2 – 4 MB |

### 2. Pustaka Python (`requirements.txt` via `pip`)
| Nama Pustaka | Versi Minimum | Fungsi Utama | Estimasi Ukuran |
| :--- | :---: | :--- | :---: |
| `requests` | `>= 2.31.0` | Komunikasi REST API ke server AI, pencarian gambar & cuaca | ~1.5 MB |
| `yt-dlp` | `>= 2024.1.0` | Mesin pengunduh video dan audio multi-platform | ~12 – 18 MB |

> **Total Estimasi Ruang Penyimpanan:** Sekitar **135 MB – 200 MB** setelah seluruh paket terpasang sepenuhnya.

---

## Daftar Kemampuan (64+ Fitur)

### A. Modul Hardware & Sensor (`modules/hardware.py`)
| Kategori | Nama Aksi | Deskripsi Fungsi | Dukungan OS |
| :--- | :--- | :--- | :--- |
| **Cahaya & Layar** | `senter_on` / `senter_off` | Menyalakan dan mematikan lampu kilat kamera | Android (Termux) |
| | `kecerahan` / `kecerahan_auto` | Mengatur kecerahan layar manual (`0–255`) atau otomatis | Android (Termux) |
| **Audio & Getar** | `volume_musik` / `ring` / `alarm` / `notif` | Mengatur tingkat volume masing-masing saluran audio | Android, Linux, macOS |
| | `getar` | Menggetarkan perangkat dalam durasi milidetik | Android (Termux) |
| | `tts_bicara` | Mengubah teks menjadi ucapan melalui speaker perangkat | Android, Linux, macOS |
| **Status & Daya** | `baterai` | Mengecek persentase, suhu, dan status pengisian daya | Android, Linux, macOS |
| | `suhu_cpu` | Membaca sensor suhu perangkat keras utama | Android, Linux |
| | `info_perangkat` | Menampilkan model perangkat, versi OS, dan arsitektur CPU | Android, Linux, macOS |
| **Jaringan** | `wifi_info` / `wifi_scan` | Menampilkan koneksi Wi-Fi aktif dan memindai jaringan sekitar | Android, Linux |
| | `wifi_on` / `wifi_off` | Mengaktifkan atau menonaktifkan modul Wi-Fi | Android (Termux) |
| **Komunikasi** | `kontak_cari` | Mencari nama dan nomor dari daftar kontak perangkat | Android (Termux) |
| | `telepon` / `sms_kirim` | Memulai panggilan telepon (dengan konfirmasi) atau draf SMS | Android (Termux) |
| **Notif & Clipboard** | `notif_baca` / `notif_kirim` | Membaca notifikasi masuk atau memunculkan notifikasi kustom | Android, Linux, macOS |
| | `clipboard_baca` / `clipboard_tulis` | Membaca atau menyalin teks ke papan klip sistem | Android, Linux, macOS |
| **Media & Lokasi** | `musik_play` / `pause` / `stop` | Mengontrol pemutar musik lokal langsung dari terminal | Android (Termux) |
| | `foto_kamera` / `lokasi_gps` | Mengambil foto cepat lewat kamera atau membaca lokasi jaringan | Android (Termux) |
| **Khusus Root** | `reboot_perangkat` / `shutdown` / `drop_cache_kernel` | Kontrol sistem tingkat lanjut *(otomatis ditolak jika belum Root)* | Rooted Device Only |

### B. Modul Software, File & Utilitas (`modules/software.py`)
| Kategori | Nama Aksi | Deskripsi Fungsi |
| :--- | :--- | :--- |
| **Audit Sistem** | `info_sistem_lengkap` | Menampilkan OS, kernel, arsitektur, status Root, RAM, Swap, Disk, suhu, dan uptime |
| **Aplikasi** | `app_buka` / `app_daftar` | Membuka aplikasi terpasang atau melihat daftar paket aplikasi |
| **Performa** | `proses_berat` / `bersih_cache` | Memantau proses pemakan RAM tertinggi dan membersihkan cache lokal |
| **File & Folder** | `file_cari` / `folder_list` / `folder_buat` | Mencari berkas secara rekursif, melihat isi direktori, dan membuat folder |
| | `file_pindah` / `file_salin` / `file_hapus_aman` | Memindahkan, menyalin, atau mengamankan berkas ke folder karantina (`trash/`) |
| **Arsip & Sandi** | `zip_buat` / `zip_ekstrak` | Mengompresi folder/berkas menjadi `.zip` dan mengekstrak arsip |
| | `hash_file` / `password_acak` / `base64` | Menghitung checksum MD5/SHA256, membuat sandi acak, serta encode/decode Base64 |
| **Jaringan & Web** | `ping_cek` / `speedtest_mini` / `cek_cuaca` | Menguji latensi jaringan, kecepatan unduh singkat, dan prakiraan cuaca kota |
| **Media & Kode** | `download_media` / `cari_gambar_pinterest` | Mengunduh video (hingga 720p) atau audio MP3 serta mencari gambar referensi |
| | `baca_file` / `tulis_file` / `Auto-Debugger` | Membaca kode, menulis skrip baru, dan memperbaiki error secara otomatis |

---

## Panduan Instalasi Step-by-Step

### Opsi 1: Pengguna Android (Termux)

1. **Siapkan Aplikasi Pendukung:**
   - Pasang **Termux** dan aplikasi pendamping **Termux:API** dari sumber yang sama (misalnya F-Droid atau rilis resmi GitHub Termux) agar izin perangkat keras dapat berjalan lancar.
   - Berikan izin yang diperlukan untuk aplikasi **Termux:API** melalui **Pengaturan Android > Aplikasi > Termux:API > Izin** (Kamera, Kontak, Telepon, Lokasi, dan Akses Notifikasi).

2. **Unduh Repositori NEXUS:**
   Buka aplikasi Termux dan jalankan perintah berikut:
   ```bash
   pkg update -y && pkg install -y git
   git clone [https://github.com/NanzStudio/NEXUS.git](https://github.com/NanzStudio/NEXUS.git)
   cd NEXUS
   ```

3. **Jalankan Installer Otomatis:**
   ```bash
   chmod +x install.sh
   bash install.sh
   ```

4. **Muat Ulang Konfigurasi Terminal & Jalankan NEXUS:**
   ```bash
   source ~/.bashrc
   nexus
   ```

---

### Opsi 2: Pengguna Linux (Ubuntu / Debian / Arch) & macOS

1. **Clone Repositori:**
   ```bash
   git clone [https://github.com/NanzStudio/NEXUS.git](https://github.com/NanzStudio/NEXUS.git)
   cd NEXUS
   ```

2. **Jalankan Installer Otomatis:**
   ```bash
   chmod +x install.sh
   bash install.sh
   ```

3. **Jalankan NEXUS:**
   ```bash
   source ~/.bashrc   # atau 'source ~/.zshrc' pada macOS/Zsh
   nexus
   ```

---

## Konfigurasi Awal & Penggunaan

### 1. First-Time Setup Wizard
Saat perintah `nexus` dijalankan untuk pertama kali, layar pengaturan awal akan memandu langkah berikut:
1. **Nama Panggilan:** Masukkan nama yang akan digunakan sebagai identitas prompt obrolanmu.
2. **Gemini API Key:**
   - Kunjungi [Google AI Studio](https://aistudio.google.com) melalui browser.
   - Masuk menggunakan akun Google, pilih **Get API key**, lalu klik **Create API key**.
   - Tempelkan kunci API tersebut pada kolom input di terminal.
3. **Konfirmasi Eksekusi Shell:** Pilih apakah NEXUS perlu meminta izin (`y/n`) sebelum mengeksekusi perintah terminal.
4. **Pemilihan Warna Aksen:** Gunakan tombol **Panah Atas / Bawah** untuk memilih tema warna antarmuka, lalu tekan **Enter**.

### 2. Perintah Bawaan Terminal
| Perintah | Deskripsi |
| :--- | :--- |
| `menu` | Menampilkan daftar lengkap seluruh perintah dan kemampuan NEXUS |
| `status` | Menampilkan ringkasan spesifikasi sistem, RAM, penyimpanan, dan suhu |
| `setting` | Membuka menu pengaturan untuk mengubah nama, tema warna, dan opsi konfirmasi |
| `memori` | Menampilkan daftar fakta pada Memori Inti serta jumlah riwayat obrolan |
| `update` | Memeriksa dan memasang pembaruan terbaru langsung dari GitHub |
| `clear` | Membersihkan layar terminal dan menampilkan kembali halaman awal |
| `reset` | Menghapus riwayat obrolan biasa dengan rincian dan konfirmasi ganda |
| `exit` | Menyimpan seluruh sesi dan keluar dari program |

---

## Troubleshooting & Pemecahan Masalah

- **Perintah `termux-*` tidak merespons / macet:** Pastikan aplikasi **Termux:API** sudah terinstal dari sumber yang sama dengan aplikasi Termux utama dan izinnya sudah diaktifkan di Pengaturan Android.
- **Pesan `Server AI sedang mengalami lonjakan permintaan (503)`:** Ini terjadi saat trafik server model utama sedang tinggi. NEXUS otomatis mencoba ulang dan mengalihkan jalur ke model cadangan; jika masih padat, tunggu beberapa detik lalu kirim ulang pesanmu.
- **Perintah `nexus` tidak dikenali setelah instalasi:** Jalankan `source ~/.bashrc` (atau `source ~/.zshrc` di macOS) untuk memuat ulang alias terminal.

---

## Syarat & Ketentuan Penggunaan

Dengan mengunduh, memodifikasi, atau menjalankan perangkat lunak **NEXUS**, pengguna menyetujui ketentuan berikut:

1. **Tujuan Penggunaan:** Perangkat lunak ini dikembangkan untuk tujuan edukasi, produktivitas, dan otomatisasi perangkat pribadi. Pengguna dilarang keras memanfaatkan fitur yang tersedia untuk tindakan yang melanggar hukum, merugikan pihak lain, atau mengakses sistem tanpa izin.
2. **Keamanan Kunci API & Data Pribadi:** Seluruh konfigurasi (`config.json`) dan riwayat percakapan (`memory.json`) disimpan secara lokal di dalam direktori `.nexus_data/`. Pengguna bertanggung jawab penuh menjaga kerahasiaan kunci API masing-masing serta tidak mengunggah folder `.nexus_data/` ke repositori publik.
3. **Hak Akses & Risiko Eksekusi:** Fitur yang menjalankan perintah sistem atau memodifikasi berkas lokal bekerja sesuai hak akses akun pengguna. Pengembang tidak bertanggung jawab atas kehilangan data akibat kelalaian penggunaan perintah sistem atau modifikasi kode oleh pihak ketiga.
4. **Penghargaan Kredit Pembuat:** Pengguna bebas mempelajari, memodifikasi, dan mendistribusikan ulang kode sumber ini sesuai ketentuan lisensi, dengan tetap mempertahankan atribusi pembuat asli (**NanzStudio**).

---

## Kredit & Lisensi

- **Pencipta & Pengembang Utama:** [NanzStudio](https://github.com/NanzStudio)
- **Mesin Kecerdasan Buatan:** Didukung oleh Google Gemini API (`gemini-3.5-flash-lite` / `gemini-2.5-flash`)
- **Pustaka Pihak Ketiga:** `yt-dlp`, `requests`, dan ekosistem `Termux:API`

### Lisensi (MIT License)
Proyek ini dilisensikan di bawah **MIT License**. Anda diizinkan untuk menggunakan, menyalin, memodifikasi, menggabungkan, memublikasikan, dan mendistribusikan salinan perangkat lunak ini dengan syarat menyertakan pemberitahuan hak cipta asli dari **NanzStudio** di setiap salinan atau bagian substansial dari perangkat lunak.

---

<div align="center">
  <sub>Dikembangkan oleh <b>NanzStudio</b> • Dibangun untuk efisiensi terminal lintas platform.</sub>
</div>
