# NEXUS

Asisten terminal berbasis Python dan Gemini API untuk Termux dan Linux. Dirancang dengan tampilan ringkas, konfirmasi perintah yang jelas, pencadangan otomatis, dukungan multi-bahasa, serta AI Skills dari repositori GitHub.

Dikembangkan oleh **NanzStudio**.

## Keunggulan Utama

* **Kontrol Perintah Aman:** Perintah shell ditampilkan tanpa border agar tidak terpotong di layar, lengkap dengan mode `Tanya dulu`, `Otomatis`, atau `Blokir shell`.
* **Multi-Bahasa:** Pilih bahasa saat setup awal atau ganti kapan saja lewat menu `setting` (`Bahasa Indonesia`, `English`, `日本語`, `Español`, `中文`).
* **Log Berwarna:** Memisahkan keluaran proses menggunakan label `[INFO]` (abu-abu), `[PERINGATAN]` (kuning), `[GALAT]` (merah), dan `[SELESAI]` (hijau).
* **AI Skills (GitHub):** Memuat file instruksi langsung dari URL repositori GitHub publik.
* **Auto-Backup & Undo:** Membuat cadangan file sebelum perubahan dan memulihkannya lewat perintah `undo`.
* **Pembaruan Otomatis:** Mendukung `git pull` maupun unduhan arsip ZIP langsung dari GitHub melalui perintah `update`.

## Fitur

* Multi-bahasa (`ID`, `EN`, `JA`, `ES`, `ZH`)
* Kontrol perintah shell (`Tanya dulu`, `Otomatis`, `Blokir shell`)
* Log berwarna (`[INFO]`, `[PERINGATAN]`, `[GALAT]`, `[SELESAI]`)
* AI Skills dari repositori GitHub
* Auto-Backup & `undo`
* Auto-update dari GitHub (`git pull` / ZIP)
* Status sistem (`status`)
* Unduh media (`yt-dlp`) & cari gambar
* Baca & tulis file lokal

## Dependensi

* `python`, `git`, `openssh` (paket Termux/Linux)
* `requests`, `yt-dlp` (pustaka Python)
* Gemini API Key

## Step by Step Instalasi (Termux)

### Langkah 1 — Perbarui Paket & Pasang Tools Dasar
```bash
pkg update && pkg upgrade -y && pkg install -y python git openssh
```

### Langkah 2 — Clone Repositori & Masuk ke Folder Proyek
```bash
git clone https://github.com/NanzStudio/NEXUS.git && cd NEXUS
```

### Langkah 3 — Pasang Dependensi Python
```bash
pip install requests yt-dlp
```

### Langkah 4 — Jalankan Program & Lengkapi Setup Awal
```bash
python3 nexus.py
```
Pilih bahasa, isi nama panggilan, **Gemini API Key** (dari Google AI Studio), mode perintah shell, dan warna tema saat diminta.

## Daftar Perintah

* `menu` : Menampilkan daftar perintah
* `skills` : Mengelola skill AI dari GitHub
* `status` : Menampilkan info sistem, RAM & suhu
* `setting` : Mengubah pengaturan, bahasa & AI
* `log` : Menampilkan 30 log perintah terakhir
* `log clear` : Menghapus log perintah
* `backup` : Menampilkan daftar backup
* `undo` : Memulihkan file dari backup terakhir
* `memori` : Menampilkan memori inti & riwayat
* `update` : Memperbarui dari GitHub
* `clear` : Membersihkan layar & banner
* `reset` : Menghapus riwayat obrolan
* `exit` : Mengakhiri sesi

## Konfigurasi & Data Lokal

Seluruh konfigurasi, memori obrolan, daftar skill, cadangan, dan riwayat log disimpan secara lokal di folder `.nexus_data/`. Folder ini otomatis diabaikan saat melakukan pembaruan melalui `update`.

## Catatan

* Proyek ini tidak berafiliasi dengan Google. Pengguna bertanggung jawab atas penggunaan API Key masing-masing.
* Mode default adalah **Tanya dulu** sehingga setiap perintah shell atau penulisan file memerlukan persetujuan sebelum dijalankan.
