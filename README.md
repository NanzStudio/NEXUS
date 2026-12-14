<div align="center">

# NEXUS v1.0
### Cross-Platform AI Terminal Co-Pilot & Safe System Automation Suite

[![Version](https://img.shields.io/badge/Version-1.0.0-00FFFF?style=for-the-badge)](https://github.com/NanzStudio/NEXUS)
[![Platform](https://img.shields.io/badge/Platform-Termux%20%7C%20Linux%20%7C%20macOS-FFFFFF?style=for-the-badge)](https://github.com/NanzStudio/NEXUS)
[![Python](https://img.shields.io/badge/Python-3.9%2B-00FFFF?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-FFFFFF?style=for-the-badge)](LICENSE)
[![Author](https://img.shields.io/badge/Github-NanzStudio-00FFFF?style=for-the-badge&logo=github)](https://github.com/NanzStudio)

**NEXUS** adalah asisten terminal cerdas berbasis AI yang ringan, presisi, dan modular—dirancang untuk mengontrol perangkat keras (*hardware*), mengelola sistem operasi (*software*), mengunduh media, serta melakukan *auto-debugging* melalui bahasa alami dengan perlindungan **Auto-Backup & Rollback**.

</div>

---

> ### PERINGATAN PENTING & SISTEM PERLINDUNGAN DATA (AUTO-BACKUP)
>
> **Harap Dibaca Sebelum Menggunakan:**
> Perangkat lunak ini memiliki kemampuan mengeksekusi perintah sistem dan mengelola berkas secara langsung. Dalam skenario tertentu, instruksi yang kurang spesifik atau kesalahan interpretasi AI berpotensi mengubah susunan berkas atau merusak file lokal.
>
> **Antisipasi & Mitigasi yang Telah Ditanamkan:**
> 1. **Otomatisasi Cadangan (Auto-Backup Snapshot):** Setiap kali NEXUS memodifikasi, memindahkan, atau menghapus berkas maupun direktori spesifik, sistem secara otomatis menyimpan cadangan (*snapshot*) ke dalam folder terisolasi (`.nexus_data/backups/`).
> 2. **Pemulihan Instan (Auto-Rollback):** Apabila terjadi kesalahan perubahan berkas atau susunan folder menjadi tidak sesuai keinginan, pengguna cukup mengetik perintah **`undo`** atau meminta AI melalui obrolan (*"Kembalikan folder seperti semula"*), dan NEXUS akan langsung memulihkan berkas dari titik cadangan terakhir secara otomatis.
> 3. **Proteksi Direktori Utama:** Perintah manipulasi massal pada direktori akar (`/`, `~`, `/sdcard`) diblokir secara otomatis demi menjaga keutuhan struktur sistem pengguna.

---

## Daftar Isi
- [Peringatan Penting & Sistem Auto-Backup](#peringatan-penting--sistem-auto-backup)
- [Keunggulan Utama](#keunggulan-utama)
- [Arsitektur & Struktur Proyek](#arsitektur--struktur-proyek)
- [Spesifikasi Dependensi & Estimasi Ukuran](#spesifikasi-dependensi--estimasi-ukuran)
- [Daftar Kemampuan (64+ Fitur)](#daftar-kemampuan-64-fitur)
- [Panduan Instalasi Step-by-Step](#panduan-instalasi-step-by-step)
- [Konfigurasi Awal & Perintah Terminal](#konfigurasi-awal--perintah-terminal)
- [Syarat & Ketentuan Penggunaan](#syarat--ketentuan-penggunaan)
- [Kredit & Lisensi](#kredit--lisensi)

---

## Keunggulan Utama

- **Sistem Auto-Backup & Rollback (`undo`):** Mencadangkan berkas secara otomatis sebelum perubahan dilakukan dan memulihkannya dalam satu perintah apabila terjadi kekeliruan.
- **Antarmuka Terminal Presisi:** Bingkai teks dan kotak informasi dihitung secara matematis agar simetris dan bebas pergeseran garis di berbagai ukuran layar terminal.
- **Interaksi Bahasa Alami:** Peka terhadap maksud perintah sehari-hari tanpa perlu menghafal sintaks yang kaku.
- **Optimasi Perangkat RAM Rendah:** Tetap berjalan responsif pada perangkat berspesifikasi terbatas (seperti Android RAM 2 GB) maupun komputer desktop.
- **First-Time Setup Wizard & Tema Dinamis:** Pengaturan awal interaktif dengan panduan jelas serta pemilihan 7 warna aksen menggunakan tombol panah dan `Enter`.
- **Pemisahan Fitur Root & Non-Root:** Mendeteksi hak akses sistem secara otomatis dan menolak eksekusi perintah khusus *superuser* secara informatif pada perangkat non-root.
- **Auto-Update Terintegrasi:** Memeriksa dan memasang pembaruan terbaru langsung dari repositori GitHub tanpa menghapus data konfigurasi maupun memori lokal.

---

## Arsitektur & Struktur Proyek

```text
NEXUS/
├── .gitignore          # Perlindungan privasi: mengecualikan API Key, memori & backup
├── install.sh          # Skrip instalasi otomatis untuk Termux, Linux, dan macOS
├── LICENSE             # Dokumen lisensi open-source MIT
├── nexus.py            # Mesin utama, Setup Wizard, UI router, dan AI orchestration
├── README.md           # Dokumentasi resmi proyek
├── requirements.txt    # Daftar pustaka Python yang diperlukan
├── version.json        # Penanda versi rilis untuk sistem pembaruan otomatis
└── modules/
    ├── __init__.py     # Inisialisasi paket modul
    ├── backup.py       # Mesin snapshot Auto-Backup & pemulihan Auto-Rollback
    ├── hardware.py     # Modul kontrol sensor & perangkat keras lintas OS (32+ aksi)
    ├── software.py     # Modul manajemen sistem, aplikasi, file & jaringan (32+ aksi)
    └── ui.py           # Mesin tema warna dinamis, pembersih Markdown, dan bingkai CLI
```

---

## Spesifikasi Dependensi & Estimasi Ukuran

Rincian paket sistem (`pkg`/`apt`/`brew`) dan pustaka Python (`pip`) beserta estimasi ruang penyimpanan yang diperlukan *(ukuran dapat bervariasi tergantung arsitektur perangkat)*:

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
- **Cahaya & Layar:** Senter menyala/mati (`senter_on`, `senter_off`), kecerahan layar manual (`0–255`), dan kecerahan otomatis.
- **Audio & Umpan Balik Fisik:** Pengaturan volume terpisah (musik, dering, alarm, notifikasi), getar perangkat, dan *Text-to-Speech* (`tts_bicara`).
- **Status & Daya:** Persentase dan kesehatan baterai, pembacaan sensor suhu CPU, serta detail model dan arsitektur perangkat.
- **Jaringan Nirkabel:** Info koneksi Wi-Fi aktif, pemindaian titik akses sekitar, toggle Wi-Fi, dan pengecekan IP lokal.
- **Komunikasi & Clipboard:** Pencarian kontak, panggilan telepon (dengan konfirmasi keamanan), draf SMS cepat, pembacaan & pengiriman notifikasi, serta manajemen *clipboard*.
- **Media, Kamera & Lokasi:** Kontrol pemutar musik lokal (*play/pause/stop*), pengambilan foto cepat via kamera, dan pembacaan koordinat lokasi jaringan.
- **Khusus Root (Terpisah):** *Reboot*, *shutdown*, pembersihan *cache* kernel, dan pengaturan mode pesawat tingkat sistem *(hanya berjalan pada perangkat berstatus Root)*.

### B. Modul Software, File & Keamanan (`modules/software.py` & `modules/backup.py`)
- **Auto-Backup & Rollback:** Pencadangan otomatis sebelum perubahan file dan pemulihan instan melalui perintah `undo`.
- **Audit Sistem Lengkap:** Menampilkan OS, versi kernel, arsitektur CPU, status akses (`Rooted`/`Non-Root`), penggunaan RAM & Swap, penyimpanan internal, suhu, dan *uptime*.
- **Manajemen Aplikasi & File:** Membuka/mencari aplikasi terpasang, mencari berkas rekursif, memindahkan/menyalin berkas, penghapusan aman ke karantina (`trash/`), pembuatan & ekstraksi arsip `.zip`, perhitungan *hash* (`MD5`/`SHA256`), generator sandi acak, serta *encode/decode* Base64.
- **Jaringan, Media & Kode:** Pengujian latensi (`ping`), *speedtest* mini, prakiraan cuaca lokal, pengunduhan video/audio multi-platform, pencarian gambar referensi, serta *Auto-Debugger* kode.

---

## Panduan Instalasi Step-by-Step

### Opsi 1: Pengguna Android (Termux)

1. **Siapkan Aplikasi Pendukung:**
   - Pasang **Termux** dan aplikasi pendamping **Termux:API** dari sumber yang sama (misalnya F-Droid atau rilis resmi GitHub Termux).
   - Berikan izin yang diperlukan untuk **Termux:API** melalui **Pengaturan Android > Aplikasi > Termux:API > Izin** (Kamera, Kontak, Telepon, Lokasi, dan Akses Notifikasi).

2. **Unduh Repositori NEXUS:**
   ```bash
   pkg update -y && pkg install -y git
   git clone https://github.com/NanzStudio/NEXUS.git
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

### Opsi 2: Pengguna Linux & macOS

1. **Clone Repositori & Jalankan Installer:**
   ```bash
   git clone https://github.com/NanzStudio/NEXUS.git
   cd NEXUS
   chmod +x install.sh
   bash install.sh
   ```

2. **Jalankan NEXUS:**
   ```bash
   source ~/.bashrc   # atau 'source ~/.zshrc' pada macOS/Zsh
   nexus
   ```

---

## Konfigurasi Awal & Perintah Terminal

### 1. First-Time Setup Wizard
Saat perintah `nexus` dijalankan pertama kali, layar pengaturan awal akan memandu:
1. **Nama Panggilan:** Identitas prompt obrolan pengguna.
2. **Gemini API Key:** Panduan langkah demi langkah mendapatkan kunci API gratis dari [Google AI Studio](https://aistudio.google.com).
3. **Konfirmasi Eksekusi Shell:** Opsi izin sebelum menjalankan perintah terminal.
4. **Warna Aksen Antarmuka:** Pemilih 7 warna tema interaktif menggunakan tombol panah dan `Enter`.

### 2. Perintah Bawaan Terminal
| Perintah | Deskripsi |
| :--- | :--- |
| `menu` | Menampilkan daftar lengkap seluruh perintah dan kemampuan NEXUS |
| `status` | Menampilkan ringkasan spesifikasi sistem, RAM, penyimpanan, dan suhu |
| `setting` | Membuka menu pengaturan untuk mengubah nama, tema warna, dan opsi konfirmasi |
| `undo` | Memulihkan berkas atau folder dari titik cadangan (*Auto-Backup*) terakhir |
| `memori` | Menampilkan daftar fakta pada Memori Inti serta jumlah riwayat obrolan |
| `update` | Memeriksa dan memasang pembaruan terbaru langsung dari GitHub |
| `clear` | Membersihkan layar terminal dan menampilkan kembali halaman awal |
| `reset` | Menghapus riwayat obrolan biasa dengan rincian dan konfirmasi ganda |
| `exit` | Menyimpan seluruh sesi dan keluar dari program |

---

## Syarat & Ketentuan Penggunaan

Dengan mengunduh, memodifikasi, atau menjalankan perangkat lunak **NEXUS**, pengguna menyetujui ketentuan berikut:

1. **Tujuan Penggunaan:** Perangkat lunak ini dikembangkan untuk tujuan edukasi, produktivitas, dan otomatisasi perangkat pribadi. Pengguna dilarang keras memanfaatkan fitur yang tersedia untuk tindakan yang melanggar hukum atau merugikan pihak lain.
2. **Keamanan Kunci API & Data Lokal:** Seluruh konfigurasi (`config.json`), riwayat percakapan (`memory.json`), dan cadangan otomatis (`backups/`) disimpan secara lokal di dalam direktori `.nexus_data/`. Pengguna bertanggung jawab penuh menjaga kerahasiaan kunci API masing-masing.
3. **Tanggung Jawab Eksekusi:** Meskipun sistem telah dilengkapi fitur *Auto-Backup* dan konfirmasi eksekusi, pengguna tetap disarankan memeriksa setiap perintah sensitif sebelum dijalankan. Pengembang tidak bertanggung jawab atas kehilangan data akibat kelalaian penggunaan atau modifikasi kode oleh pihak ketiga.
4. **Atribusi Pembuat:** Pengguna bebas mempelajari, memodifikasi, dan mendistribusikan ulang kode sumber ini sesuai ketentuan lisensi dengan tetap mempertahankan kredit pembuat asli (**NanzStudio**).

---

## Kredit & Lisensi

- **Pencipta & Pengembang Utama:** [NanzStudio](https://github.com/NanzStudio)
- **Mesin Kecerdasan Buatan:** Didukung oleh Google Gemini API (`gemini-3.5-flash-lite` / `gemini-2.5-flash`)
- **Pustaka Pendukung:** `yt-dlp`, `requests`, dan ekosistem `Termux:API`

### Lisensi (MIT License)
Proyek ini dilisensikan di bawah **MIT License**. Anda diizinkan untuk menggunakan, menyalin, memodifikasi, menggabungkan, memublikasikan, dan mendistribusikan salinan perangkat lunak ini dengan syarat menyertakan pemberitahuan hak cipta asli dari **NanzStudio** di setiap salinan atau bagian substansial dari perangkat lunak.

---

<div align="center">
  <sub>Dikembangkan oleh <b>NanzStudio</b> • Dibangun untuk presisi, keamanan data, dan efisiensi terminal lintas platform.</sub>
</div>
