# NEXUS

Asisten terminal berbasis Python dan Gemini API untuk Termux dan Linux. Dirancang dengan tampilan ringkas, konfirmasi perintah yang jelas, pencadangan otomatis, serta dukungan AI Skills dari repositori GitHub.

Dikembangkan oleh **NanzStudio**.

## Fitur Utama

* **Kontrol Perintah Aman:** Perintah shell ditampilkan tanpa border agar tidak terpotong di layar kecil, dengan mode `Tanya dulu`, `Otomatis`, atau `Blokir shell`.
* **Log Berwarna:** Memisahkan keluaran proses menggunakan label `[INFO]` (abu-abu), `[PERINGATAN]` (kuning), `[GALAT]` (merah), dan `[SELESAI]` (hijau).
* **AI Skills (GitHub):** Memuat file instruksi (`SKILL.md`, `README.md`, atau file teks) langsung dari URL repositori GitHub publik.
* **Auto-Backup & Undo:** Membuat cadangan file sebelum perubahan dan memulihkannya melalui perintah `undo`.
* **Pembaruan Otomatis:** Mendukung `git pull` maupun unduhan arsip ZIP langsung dari GitHub melalui perintah `update`.
* **Utilitas Terintegrasi:** Informasi sistem (`status`), pengunduh media (`yt-dlp`), pencarian gambar, dan pembaca/penulis file lokal.

## Instalasi (Termux)

1. Perbarui paket dan pasang dependensi dasar:
   pkg update && pkg upgrade -y && pkg install -y python git openssh

2. Clone repositori ini:
   git clone https://github.com/NanzStudio/NEXUS.git && cd NEXUS

3. Pasang pustaka Python:
   pip install requests yt-dlp

4. Jalankan program:
   python3 nexus.py

Pada penggunaan pertama, ikuti panduan setup awal untuk mengisi nama panggilan, Gemini API Key (dari Google AI Studio), mode perintah shell, dan warna tema.

## Daftar Perintah

* `menu` : Menampilkan daftar perintah
* `skills` : Mengelola skill AI dari GitHub
* `status` : Menampilkan info sistem, RAM & suhu
* `setting` : Mengubah pengaturan & AI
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
