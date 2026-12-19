<div align="center">

# NEXUS v1.2.4
### Cross-Platform AI Terminal Co-Pilot & System Automation Suite

[![Version](https://img.shields.io/badge/Version-1.2.4-00FFFF?style=for-the-badge)](https://github.com/NanzStudio/NEXUS)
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
- [Dependensi & Fitur](#dependensi--fitur)
- [Panduan Instalasi Step-by-Step](#panduan-instalasi-step-by-step)
- [Konfigurasi Awal & Penggunaan](#konfigurasi-awal--penggunaan)
- [Troubleshooting & Pemecahan Masalah](#troubleshooting--pemecahan-masalah)
- [Syarat & Ketentuan Penggunaan](#syarat--ketentuan-penggunaan)
- [Kredit & Lisensi](#kredit--lisensi)

---

## Keunggulan Utama

- **Interaksi Bahasa Alami (Zero Rigid Commands):** Cukup ketik perintah seperti mengobrol biasa (contoh: *"Nyalain senter"*, *"Cek sisa baterai"*, *"Unduh video dari tautan ini"*, atau *"Cek info sistem lengkap"*).
- **Dukungan Multi-Bahasa:** Mendukung pemilihan bahasa saat login/setup awal maupun di menu pengaturan (`Bahasa Indonesia`, `English`, `日本語`, `Español`, `中文`).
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

## Dependensi & Fitur

### Dependensi
- `python` (3.9+), `ffmpeg`, `termux-api` (Termux), `git`, `curl`
- `requests`, `yt-dlp`
- Gemini API Key

### Fitur
- Interaksi bahasa alami & multi-bahasa (`ID`, `EN`, `JA`, `ES`, `ZH`)
- Kontrol hardware & sensor (`senter`, `kecerahan`, `volume`, `getar`, `tts`, `baterai`, `suhu_cpu`, `wifi`, `kamera`, `gps`, `root` actions)
- Manajemen software & file (`info_sistem_lengkap`, `app_buka`/`app_daftar`, `proses_berat`, `bersih_cache`, operasi file/folder, `zip`, `hash`/`password`/`base64`, `ping`/`speedtest`/`cek_cuaca`, `download_media`, `cari_gambar_pinterest`, `baca_file`/`tulis_file`/`Auto-Debugger`)
- Memori dua kategori, smart loop detector, auto-fallback API & auto-update GitHub

---

## Panduan Instalasi Step-by-Step

### Step 1: Perbarui Paket & Pasang Dependensi Sistem
- **Android (Termux):** Pasang **Termux** dan **Termux:API** dari sumber yang sama, aktifkan izin **Termux:API** di Pengaturan Android, lalu jalankan:
  ```bash
  pkg update -y && pkg install -y python ffmpeg termux-api git curl
  ```
- **Linux / macOS:**
  ```bash
  git clone https://github.com/NanzStudio/NEXUS.git
  cd NEXUS
  chmod +x install.sh
  bash install.sh
  ```

### Step 2: Clone Repositori & Masuk ke Folder Proyek (Termux)
```bash
git clone https://github.com/NanzStudio/NEXUS.git
cd NEXUS
```

### Step 3: Pasang Pustaka Python
```bash
pip install -r requirements.txt
```
*(Atau jalankan `chmod +x install.sh && bash install.sh` untuk instalasi otomatis.)*

### Step 4: Muat Ulang Shell & Jalankan NEXUS
```bash
source ~/.bashrc
nexus
```
*(Gunakan `source ~/.zshrc` jika memakai Zsh/macOS, atau jalankan `python3 nexus.py` langsung dari folder proyek.)*

---

## Konfigurasi Awal & Penggunaan

### 1. First-Time Setup Wizard
Saat perintah `nexus` dijalankan untuk pertama kali, layar pengaturan awal akan memandu langkah berikut:
1. **Bahasa:** Pilih bahasa yang diinginkan (`Bahasa Indonesia`, `English`, `日本語`, `Español`, `中文`).
2. **Nama Panggilan:** Masukkan nama yang akan digunakan sebagai identitas prompt obrolanmu.
3. **Gemini API Key:**
   - Kunjungi [Google AI Studio](https://aistudio.google.com) melalui browser.
   - Masuk menggunakan akun Google, pilih **Get API key**, lalu klik **Create API key**.
   - Tempelkan kunci API tersebut pada kolom input di terminal.
4. **Konfirmasi Eksekusi Shell:** Pilih apakah NEXUS perlu meminta izin (`y/n`) sebelum mengeksekusi perintah terminal.
5. **Pemilihan Warna Aksen:** Gunakan tombol **Panah Atas / Bawah** untuk memilih tema warna antarmuka, lalu tekan **Enter**.

### 2. Perintah Bawaan Terminal
| Perintah | Deskripsi |
| :--- | :--- |
| `menu` | Menampilkan daftar lengkap seluruh perintah dan kemampuan NEXUS |
| `status` | Menampilkan ringkasan spesifikasi sistem, RAM, penyimpanan, dan suhu |
| `setting` | Membuka menu pengaturan untuk mengubah nama, bahasa, tema warna, dan opsi konfirmasi |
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
