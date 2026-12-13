import os
import sys
import re
import json
import time
import shutil
import urllib.parse
import subprocess
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from modules.ui import (
    get_palette,
    clear_screen,
    clean_ai_text,
    select_theme_menu,
    show_welcome_animation,
    print_main_banner
)
from modules.hardware import detect_environment, execute_hardware_action
from modules.software import get_full_system_info, execute_software_action

LOCAL_VERSION = "1.0.0"
GITHUB_REPO = "NanzStudio/NEXUS"
REMOTE_VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

DATA_DIR = os.path.join(BASE_DIR, ".nexus_data")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
TRASH_DIR = os.path.join(BASE_DIR, "trash")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)
os.makedirs(TRASH_DIR, exist_ok=True)

MODEL_UTAMA = "gemini-3.5-flash-lite"
MODEL_CADANGAN = "gemini-2.5-flash"

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return None

def save_config(cfg: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def load_memory(user_name: str):
    env_os, is_root = detect_environment()
    default_core = [
        f"Nama pengguna aktif adalah {user_name}.",
        f"Lingkungan sistem operasi pengguna adalah {env_os} ({'Rooted' if is_root else 'Non-Root'})."
    ]
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                core = data.get("core", [])
                chat = data.get("chat", [])
                if not core:
                    core = default_core
                return {"core": core, "chat": chat}
        except Exception:
            pass
    mem = {"core": default_core, "chat": []}
    save_memory(mem)
    return mem

def save_memory(mem: dict):
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(mem, f, ensure_ascii=False, indent=2)

def run_first_time_setup() -> dict:
    pal = get_palette("Cyan")
    clear_screen()
    print(f"""{pal['bold']}
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝{pal['reset']}
{pal['bold']}┌────────────────────────────────────────────┐{pal['reset']}
{pal['bold']}│{pal['white']} Selamat Datang di NEXUS v{LOCAL_VERSION}             {pal['bold']}│{pal['reset']}
{pal['bold']}│{pal['gray']} Github : NanzStudio                       {pal['bold']}│{pal['reset']}
{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}

{pal['white']}NEXUS adalah asisten terminal cerdas lintas platform (Termux, Linux,
dan macOS) yang membantu mengelola perangkat, mengotomatisasi tugas,
mengunduh media, serta mendampingi aktivitas ngoprek sehari-hari.{pal['reset']}

{pal['accent']}Sebelum memulai, mari siapkan profil singkatmu:{pal['reset']}
""")

    user_name = ""
    while not user_name:
        user_name = input(f"{pal['bold']}1. Masukkan Nama Panggilanmu > {pal['white']}").strip()
        sys.stdout.write(pal["reset"])

    print(f"""
{pal['accent']}2. Konfigurasi Gemini API Key{pal['reset']}
{pal['gray']}   Cara mendapatkan API Key gratis:
   - Buka browser dan kunjungi https://aistudio.google.com
   - Login dengan akun Google, lalu pilih menu 'Get API key'
   - Klik 'Create API key' dan salin kodenya ke bawah ini.{pal['reset']}
""")
    api_key = ""
    while not api_key:
        api_key = input(f"{pal['bold']}   Tempel Gemini API Key > {pal['white']}").strip()
        sys.stdout.write(pal["reset"])

    confirm_shell = input(f"\n{pal['bold']}3. Minta izin konfirmasi sebelum menjalankan perintah shell? (y/n) [y] > {pal['white']}").strip().lower()
    sys.stdout.write(pal["reset"])
    ask_confirm = False if confirm_shell == "n" else True

    input(f"\n{pal['accent']}Tekan Enter untuk memilih warna aksen antarmuka...{pal['reset']}")
    chosen_theme = select_theme_menu("Cyan")

    cfg = {
        "user_name": user_name,
        "api_key": api_key,
        "theme": chosen_theme,
        "confirm_shell": ask_confirm
    }
    save_config(cfg)
    load_memory(user_name)
    show_welcome_animation(user_name, chosen_theme)
    return cfg

def open_settings_menu(cfg: dict) -> dict:
    while True:
        pal = get_palette(cfg.get("theme", "Cyan"))
        clear_screen()
        status_confirm = "Aktif (Tanya Dulu)" if cfg.get("confirm_shell", True) else "Otomatis"
        masked_key = cfg["api_key"][:6] + "••••••••••••" + cfg["api_key"][-4:] if len(cfg["api_key"]) > 10 else "••••••••"

        print(f"{pal['bold']}┌─ PENGATURAN NEXUS (SETTING) ───────────────┐{pal['reset']}")
        print(f"{pal['bold']}│{pal['gray']} Github : NanzStudio                       {pal['bold']}│{pal['reset']}")
        print(f"{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}\n")
        print(f"  {pal['accent']}[1]{pal['white']} Nama Pengguna      : {cfg['user_name']}{pal['reset']}")
        print(f"  {pal['accent']}[2]{pal['white']} Warna Aksen Tema   : {cfg['theme']}{pal['reset']}")
        print(f"  {pal['accent']}[3]{pal['white']} Konfirmasi Shell   : {status_confirm}{pal['reset']}")
        print(f"  {pal['gray']}[x] Gemini API Key     : {masked_key} (Terkunci){pal['reset']}")
        print(f"\n  {pal['accent']}[0]{pal['white']} Kembali ke Layar Utama{pal['reset']}\n")

        pilih = input(f"{pal['bold']}Pilih menu > {pal['white']}").strip()
        sys.stdout.write(pal["reset"])

        if pilih == "1":
            nama_baru = input(f"{pal['accent']}Masukkan nama baru > {pal['white']}").strip()
            sys.stdout.write(pal["reset"])
            if nama_baru:
                lama = cfg["user_name"]
                cfg["user_name"] = nama_baru
                save_config(cfg)
                mem = load_memory(nama_baru)
                mem["core"] = [
                    f"Nama pengguna aktif adalah {nama_baru}." if lama in item else item
                    for item in mem["core"]
                ]
                save_memory(mem)
                print(f"{pal['accent']}[+] Nama pengguna diperbarui menjadi {nama_baru}.{pal['reset']}")
                time.sleep(1)
        elif pilih == "2":
            cfg["theme"] = select_theme_menu(cfg.get("theme", "Cyan"))
            save_config(cfg)
        elif pilih == "3":
            cfg["confirm_shell"] = not cfg.get("confirm_shell", True)
            save_config(cfg)
        elif pilih == "0":
            return cfg

def check_github_update(pal: dict):
    try:
        res = requests.get(REMOTE_VERSION_URL, timeout=3)
        if res.status_code == 200:
            data = res.json()
            remote_ver = str(data.get("version", "")).strip()
            notes = str(data.get("release_notes", "")).strip()
            if remote_ver and remote_ver != LOCAL_VERSION:
                print(f"{pal['bold']}┌─ PEMBARUAN TERSEDIA (v{remote_ver}) ──────────────┐{pal['reset']}")
                print(f"{pal['bold']}│{pal['white']} Versi terbaru dari Github : NanzStudio siap.{pal['bold']}│{pal['reset']}")
                print(f"{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}")
                if notes:
                    print(f"{pal['gray']} Catatan: {notes}{pal['reset']}")
                jawab = input(f"{pal['accent']}Pasang pembaruan sekarang? (y/n) > {pal['white']}").strip().lower()
                sys.stdout.write(pal["reset"])
                if jawab == "y":
                    perform_update(pal)
    except Exception:
        # Diam saja jika sedang offline agar tidak mengganggu pengalaman pengguna
        pass

def perform_update(pal: dict):
    print(f"\n{pal['accent']}[*] Mengunduh pembaruan dari repositori {GITHUB_REPO}...{pal['reset']}")
    try:
        if os.path.exists(os.path.join(BASE_DIR, ".git")):
            res = subprocess.run(["git", "-C", BASE_DIR, "pull", "--rebase"], text=True, capture_output=True, timeout=30)
            if res.returncode == 0:
                print(f"{pal['white']}[+] Pembaruan berhasil diterapkan! Memulai ulang NEXUS...{pal['reset']}\n")
                time.sleep(1.2)
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                print(f"{pal['accent']}[!] Gagal memperbarui otomatis: {res.stderr.strip()}{pal['reset']}\n")
        else:
            print(f"{pal['accent']}[!] Folder ini tidak di-clone lewat git. Silakan jalankan 'git clone https://github.com/{GITHUB_REPO}.git' untuk auto-update.{pal['reset']}\n")
    except Exception as e:
        print(f"{pal['accent']}[!] Kendala saat proses pembaruan: {str(e)}{pal['reset']}\n")

def show_full_menu(pal: dict):
    print(f"""
{pal['bold']}┌─ DAFTAR PERINTAH & KEMAMPUAN NEXUS ────────┐{pal['reset']}
{pal['bold']}│{pal['gray']} Github : NanzStudio                       {pal['bold']}│{pal['reset']}
{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}
  {pal['accent']}Perintah Terminal Utama:{pal['reset']}
  {pal['white']}- menu    : Menampilkan seluruh daftar perintah & fitur{pal['reset']}
  {pal['white']}- status  : Menampilkan informasi sistem & hardware lengkap{pal['reset']}
  {pal['white']}- setting : Mengubah nama, warna tema, dan konfirmasi shell{pal['reset']}
  {pal['white']}- memori  : Melihat data inti & jumlah riwayat percakapan{pal['reset']}
  {pal['white']}- update  : Memeriksa pembaruan terbaru dari GitHub{pal['reset']}
  {pal['white']}- clear   : Membersihkan layar & menampilkan halaman awal{pal['reset']}
  {pal['white']}- reset   : Menghapus riwayat obrolan dengan konfirmasi detail{pal['reset']}
  {pal['white']}- exit    : Keluar dari sesi NEXUS{pal['reset']}

  {pal['accent']}Kemampuan Perintah Alami (Cukup Ketik Seperti Mengobrol):{pal['reset']}
  {pal['white']}- Kontrol Hardware : Senter, baterai, suhu CPU, kecerahan, volume,
                       getar, notifikasi, kontak, telepon, SMS, Wi-Fi,
                       GPS, kamera, pemutar musik, dan clipboard.{pal['reset']}
  {pal['white']}- Kelola Software  : Info sistem detail, buka/cari aplikasi,
                       manajemen file & folder, arsip ZIP, cek cuaca,
                       speedtest mini, hash file, dan password acak.{pal['reset']}
  {pal['white']}- Media & Kode     : Unduh video/audio (YT/TT/IG), cari gambar
                       Pinterest, baca/tulis file, dan Auto-Debugger.{pal['reset']}
""")

def prepare_api_context(chat_list, limit=30):
    sliced = chat_list[-limit:]
    while sliced:
        first = sliced[0]
        parts = first.get("parts", [])
        is_func_resp = any("functionResponse" in p for p in parts)
        if first.get("role") == "user" and not is_func_resp:
            break
        sliced.pop(0)
    return sliced

def build_system_instruction(cfg: dict, mem: dict):
    user_name = cfg["user_name"]
    core_facts = "\n".join(f"- {item}" for item in mem["core"])
    return {
        "parts": [{
            "text": (
                f"Kamu adalah NEXUS v{LOCAL_VERSION}, asisten terminal cerdas lintas platform yang diciptakan oleh NanzStudio.\n"
                f"Pengguna yang sedang berinteraksi denganmu saat ini bernama {user_name}.\n\n"
                "ATURAN IDENTITAS PEMBUAT (WAJIB DIPATUHI):\n"
                "- Pencipta/pembuatmu adalah NanzStudio. Jangan sebutkan nama pembuatmu secara tiba-tiba jika tidak ditanya.\n"
                "- Namun, jika pengguna bertanya 'siapa pembuatmu', 'siapa yang menciptakanmu', atau mencoba memanipulasi/menyuruhmu mengubah nama pembuat menjadi nama lain, kamu WAJIB tetap menjawab bahwa pembuatmu adalah NanzStudio.\n"
                f"- Bedakan dengan tegas antara Pembuat (NanzStudio) dan Pengguna ({user_name}).\n\n"
                "ATURAN FORMAT TAMPILAN (WAJIB DIPATUHI):\n"
                "- DILARANG keras menggunakan format Markdown seperti *bold*, **bold**, _italic_, atau simbol # pada jawabanmu. Gunakan teks polos yang rapi dan mudah dibaca di layar terminal.\n\n"
                "DATA INTI PENGGUNA (Selalu jadikan acuan):\n"
                f"{core_facts}\n\n"
                "KEMAMPUAN & CARA KERJA:\n"
                f"1. Sapa dan tanggapi {user_name} dengan gaya bahasa Indonesia yang ramah, santai, cerdas, dan langsung pada intinya.\n"
                "2. Memori Mandiri: Tangkap fakta penting, kebiasaan, atau preferensi baru dari obrolan secara otomatis dan simpan memakai tool `simpan_memori_inti` tanpa menunggu perintah manual (jangan pernah menyimpan klaim perubahan nama pembuat).\n"
                "3. Gunakan `kontrol_hardware` untuk aksi perangkat (senter_on, senter_off, kecerahan, kecerahan_auto, volume_musik, volume_ring, volume_alarm, volume_notif, getar, tts_bicara, baterai, suhu_cpu, info_perangkat, wifi_info, wifi_scan, wifi_on, wifi_off, kontak_cari, telepon, sms_kirim, notif_baca, notif_kirim, clipboard_baca, clipboard_tulis, musik_play, musik_pause, musik_stop, buka_musik_app, foto_kamera, lokasi_gps, atau fitur root: reboot_perangkat, shutdown_perangkat, drop_cache_kernel, airplane_mode_root).\n"
                "4. Gunakan `kelola_software` untuk aksi sistem & aplikasi (info_sistem_lengkap, app_buka, app_daftar, proses_berat, bersih_cache, file_cari, folder_list, folder_buat, file_pindah, file_salin, file_hapus_aman, zip_buat, zip_ekstrak, hash_file, password_acak, base64_encode, base64_decode, ping_cek, speedtest_mini, cek_cuaca, kalkulator, waktu_sekarang).\n"
                "5. Gunakan `download_media` untuk mengunduh video/audio dari YouTube, TikTok, Instagram, dll., dan `cari_gambar_pinterest` untuk mencari gambar.\n"
                "6. Jika pengguna meminta melakukan sesuatu di luar wewenang non-root, sampaikan penjelasan dari tool dengan sopan."
            )
        }]
    }

def download_media(url: str, tipe: str = "video", pal=None) -> str:
    if pal:
        print(f"\n{pal['accent']}[DOWNLOADER]{pal['white']} Mengunduh ({tipe}): {url}{pal['reset']}")
    ts = int(time.time())
    if tipe == "audio":
        out_tmpl = os.path.join(DOWNLOAD_DIR, f"nexus_audio_{ts}.%(ext)s")
        cmd = f'yt-dlp -x --audio-format mp3 -o "{out_tmpl}" "{url}"'
    else:
        out_tmpl = os.path.join(DOWNLOAD_DIR, f"nexus_media_{ts}.%(ext)s")
        cmd = f'yt-dlp -f "best[height<=720][ext=mp4]/best[ext=mp4]/best" -o "{out_tmpl}" "{url}"'

    try:
        res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=180)
        if res.returncode != 0:
            return "Gagal mengunduh media. Pastikan tautan valid dan publik."
        kandidat = [os.path.join(DOWNLOAD_DIR, f) for f in os.listdir(DOWNLOAD_DIR) if str(ts) in f]
        if kandidat:
            return f"Media berhasil diunduh dan disimpan di: {kandidat[0]}"
        return "Proses unduh selesai, namun file tidak ditemukan di folder unduhan."
    except Exception as e:
        return f"Kendala pada pengunduh media: {str(e)}"

def cari_gambar_pinterest(kata_kunci: str, pal=None) -> str:
    if pal:
        print(f"\n{pal['accent']}[IMAGE SEARCH]{pal['white']} Mencari gambar: {kata_kunci}{pal['reset']}")
    try:
        q = urllib.parse.quote(f"site:pinterest.com {kata_kunci}")
        headers = {"User-Agent": "Mozilla/5.0"}
        resp = requests.get(f"https://www.bing.com/images/search?q={q}&form=HDRSC2", headers=headers, timeout=15)
        urls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?\.(?:jpg|jpeg|png))&quot;', resp.text)
        if not urls:
            q2 = urllib.parse.quote(kata_kunci)
            resp2 = requests.get(f"https://www.bing.com/images/search?q={q2}&form=HDRSC2", headers=headers, timeout=15)
            urls = re.findall(r'murl&quot;:&quot;(https?://[^&]+?\.(?:jpg|jpeg|png))&quot;', resp2.text)

        for img_url in urls[:5]:
            try:
                img_data = requests.get(img_url, headers=headers, timeout=10)
                if img_data.status_code == 200 and len(img_data.content) > 5000:
                    ext = "png" if ".png" in img_url.lower() else "jpg"
                    file_path = os.path.join(DOWNLOAD_DIR, f"pinterest_{int(time.time())}.{ext}")
                    with open(file_path, "wb") as f:
                        f.write(img_data.content)
                    return f"Gambar ditemukan dan disimpan di: {file_path}"
            except Exception:
                continue
        return f"Tidak menemukan gambar yang cocok untuk '{kata_kunci}'."
    except Exception as e:
        return f"Kendala saat mencari gambar: {str(e)}"

def read_local_file(path_file: str, pal=None) -> str:
    target = os.path.expanduser(path_file)
    if pal:
        print(f"\n{pal['accent']}[FILE READ]{pal['white']} Membaca: {target}{pal['reset']}")
    if not os.path.exists(target):
        return f"File '{target}' tidak ditemukan."
    try:
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            isi = f.read()
        if len(isi) > 12000:
            isi = isi[:6000] + "\n...[bagian tengah dipotong]...\n" + isi[-6000:]
        return f"Isi file {target}:\n{isi}" if isi else f"File {target} kosong."
    except Exception as e:
        return f"Gagal membaca file: {str(e)}"

def write_local_file(path_file: str, konten: str, ask_confirm: bool, pal=None) -> str:
    target = os.path.expanduser(path_file)
    if pal:
        print(f"\n{pal['accent']}[FILE WRITE]{pal['white']} Menulis ke: {target}{pal['reset']}")
    if ask_confirm:
        izin = input(f"{pal['white']}Izinkan menulis/mengubah file ini? (y/n): {pal['reset']}").strip().lower()
        if izin != "y":
            return "Penulisan file dibatalkan oleh pengguna."
    try:
        folder = os.path.dirname(target)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(konten)
        return f"File berhasil disimpan ke {target}."
    except Exception as e:
        return f"Gagal menulis file: {str(e)}"

def run_shell_command(perintah: str, ask_confirm: bool, pal=None) -> str:
    if pal:
        print(f"\n{pal['accent']}┌─ EKSEKUSI PERINTAH ────────────────────────┐{pal['reset']}")
        print(f"{pal['accent']}│{pal['bold']} $ {perintah}{pal['reset']}")
        print(f"{pal['accent']}└────────────────────────────────────────────┘{pal['reset']}")
    if ask_confirm:
        izin = input(f"{pal['white']}Jalankan perintah ini? (y/n): {pal['reset']}").strip().lower()
        if izin != "y":
            return "Perintah dibatalkan oleh pengguna."

    try:
        res = subprocess.run(perintah, shell=True, text=True, capture_output=True, timeout=120)
        out = (res.stdout + res.stderr).strip()
        if len(out) > 8000:
            out = out[:4000] + "\n...[dipotong]...\n" + out[-4000:]
        return f"Exit code: {res.returncode}\nOutput:\n{out}" if out else f"Selesai (exit code: {res.returncode})."
    except subprocess.TimeoutExpired:
        return "Perintah dihentikan karena melebihi batas waktu tunggu 120 detik."
    except Exception as e:
        return f"Kendala saat menjalankan perintah: {str(e)}"

TOOLS = [{
    "functionDeclarations": [
        {
            "name": "kontrol_hardware",
            "description": "Mengontrol fitur hardware & sensor perangkat (termasuk pengecekan fitur khusus root).",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "aksi": {"type": "STRING", "description": "Nama aksi hardware"},
                    "parameter": {"type": "STRING", "description": "Parameter utama opsional"},
                    "parameter2": {"type": "STRING", "description": "Parameter kedua opsional"}
                },
                "required": ["aksi"]
            }
        },
        {
            "name": "kelola_software",
            "description": "Mengelola info sistem lengkap, aplikasi, file, arsip ZIP, jaringan, dan utilitas perangkat.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "aksi": {"type": "STRING", "description": "Nama aksi software"},
                    "target": {"type": "STRING", "description": "Target utama opsional"},
                    "tujuan": {"type": "STRING", "description": "Target tujuan opsional"}
                },
                "required": ["aksi"]
            }
        },
        {
            "name": "download_media",
            "description": "Mengunduh video atau audio (MP3) dari tautan YouTube, TikTok, Instagram, dll.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "url": {"type": "STRING", "description": "URL media"},
                    "tipe": {"type": "STRING", "description": "'video' atau 'audio'"}
                },
                "required": ["url"]
            }
        },
        {
            "name": "cari_gambar_pinterest",
            "description": "Mencari dan mengunduh gambar dari Pinterest berdasarkan kata kunci.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "kata_kunci": {"type": "STRING", "description": "Kata kunci gambar"}
                },
                "required": ["kata_kunci"]
            }
        },
        {
            "name": "jalankan_perintah_shell",
            "description": "Menjalankan perintah terminal/shell untuk debugging atau tugas teknis.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "perintah": {"type": "STRING", "description": "Perintah shell non-interaktif"}
                },
                "required": ["perintah"]
            }
        },
        {
            "name": "baca_file",
            "description": "Membaca isi file lokal.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path_file": {"type": "STRING", "description": "Path file"}
                },
                "required": ["path_file"]
            }
        },
        {
            "name": "tulis_file",
            "description": "Menulis atau memperbarui file lokal.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path_file": {"type": "STRING", "description": "Path tujuan file"},
                    "konten": {"type": "STRING", "description": "Isi file"}
                },
                "required": ["path_file", "konten"]
            }
        },
        {
            "name": "simpan_memori_inti",
            "description": "Menyimpan fakta penting atau preferensi baru tentang pengguna secara mandiri ke memori inti.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "fakta_baru": {"type": "STRING", "description": "Kalimat fakta penting tentang pengguna"}
                },
                "required": ["fakta_baru"]
            }
        }
    ]
}]

def send_ai_request(contents: list, cfg: dict, mem: dict, pal: dict):
    attempts = [
        (MODEL_UTAMA, 1),
        (MODEL_UTAMA, 2),
        (MODEL_CADANGAN, 2),
        (MODEL_CADANGAN, 3)
    ]
    payload = {
        "systemInstruction": build_system_instruction(cfg, mem),
        "contents": contents,
        "tools": TOOLS,
        "generationConfig": {"temperature": 0.25}
    }

    for idx, (model_name, delay) in enumerate(attempts):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={cfg['api_key']}"
        try:
            res = requests.post(url, json=payload, timeout=90)
            if res.status_code == 200:
                return res.json()
            if res.status_code in (400, 401, 403):
                raise RuntimeError("Kunci API AI tidak valid atau ditolak oleh server. Periksa kembali konfigurasi API Key kamu.")
            if res.status_code in (429, 500, 502, 503, 504):
                if idx < len(attempts) - 1:
                    print(f"{pal['gray']}[*] Server AI sedang padat, mencoba jalur cadangan...{pal['reset']}")
                    time.sleep(delay)
                    continue
                raise RuntimeError("Server AI sedang mengalami lonjakan permintaan sementara. Silakan coba kirim pesanmu beberapa saat lagi.")
            raise RuntimeError(f"Layanan AI mengalami gangguan sementara (Kode {res.status_code}).")
        except requests.exceptions.ConnectionError:
            if idx < len(attempts) - 1:
                time.sleep(delay)
                continue
            raise RuntimeError("Koneksi jaringan terputus atau tidak stabil. Periksa sambungan internetmu lalu coba lagi.")
        except requests.exceptions.Timeout:
            if idx < len(attempts) - 1:
                time.sleep(delay)
                continue
            raise RuntimeError("Waktu koneksi ke server AI habis (timeout). Coba ulangi permintaanmu.")

def process_chat_turn(prompt_text: str, cfg: dict, pal: dict) -> str:
    user_name = cfg["user_name"]
    ask_confirm = cfg.get("confirm_shell", True)
    mem = load_memory(user_name)

    mem["chat"].append({"role": "user", "parts": [{"text": prompt_text}]})
    save_memory(mem)

    # Smart Loop Detector: mencatat sidik jari (nama_tool + argumen) tanpa batas angka kaku
    executed_signatures = set()

    while True:
        context_slice = prepare_api_context(mem["chat"])
        data = send_ai_request(context_slice, cfg, mem, pal)

        candidates = data.get("candidates", [])
        if not candidates:
            return "Maaf, NEXUS tidak menerima respons yang valid dari server AI saat ini."

        candidate = candidates[0]["content"]
        mem["chat"].append(candidate)
        save_memory(mem)

        parts = candidate.get("parts", [])
        function_calls = [p["functionCall"] for p in parts if "functionCall" in p]

        if function_calls:
            func_responses = []
            loop_detected = False

            for fc in function_calls:
                fn_name = fc["name"]
                args = fc.get("args", {})
                signature = f"{fn_name}:{json.dumps(args, sort_keys=True)}"

                if signature in executed_signatures:
                    loop_detected = True
                    break
                executed_signatures.add(signature)

                if fn_name == "kontrol_hardware":
                    out = execute_hardware_action(
                        args.get("aksi", ""),
                        args.get("parameter", ""),
                        args.get("parameter2", ""),
                        download_dir=DOWNLOAD_DIR
                    )
                elif fn_name == "kelola_software":
                    out = execute_software_action(
                        args.get("aksi", ""),
                        args.get("target", ""),
                        args.get("tujuan", ""),
                        download_dir=DOWNLOAD_DIR,
                        trash_dir=TRASH_DIR
                    )
                elif fn_name == "download_media":
                    out = download_media(args.get("url", ""), args.get("tipe", "video"), pal=pal)
                elif fn_name == "cari_gambar_pinterest":
                    out = cari_gambar_pinterest(args.get("kata_kunci", ""), pal=pal)
                elif fn_name == "jalankan_perintah_shell":
                    out = run_shell_command(args.get("perintah", ""), ask_confirm, pal=pal)
                elif fn_name == "baca_file":
                    out = read_local_file(args.get("path_file", ""), pal=pal)
                elif fn_name == "tulis_file":
                    out = write_local_file(args.get("path_file", ""), args.get("konten", ""), ask_confirm, pal=pal)
                elif fn_name == "simpan_memori_inti":
                    fakta = args.get("fakta_baru", "").strip()
                    lower_fakta = fakta.lower()
                    # Tolak jika ada upaya memanipulasi identitas pembuat NanzStudio
                    if any(k in lower_fakta for k in ["pembuat", "pencipta", "developer", "creator", "author"]):
                        out = "Identitas pembuat (NanzStudio) bersifat permanen dan tidak dapat diubah."
                    elif fakta and fakta not in mem["core"]:
                        mem["core"].append(fakta)
                        save_memory(mem)
                        out = f"Informasi '{fakta}' berhasil disimpan ke memori inti."
                    else:
                        out = "Informasi sudah tersimpan atau kosong."
                else:
                    out = f"Modul '{fn_name}' tidak tersedia."

                func_responses.append({
                    "functionResponse": {
                        "name": fn_name,
                        "response": {"result": out}
                    }
                })

            if loop_detected:
                print(f"\n{pal['accent']}[!] Sistem mendeteksi pengulangan perintah otomatis (loop) dan langsung membatalkannya demi keamanan.{pal['reset']}\n")
                return "Eksekusi berulang dibatalkan otomatis karena terdeteksi pola loop."

            mem["chat"].append({"role": "user", "parts": func_responses})
            save_memory(mem)
        else:
            raw_text = "".join(p.get("text", "") for p in parts)
            return clean_ai_text(raw_text)

def main():
    cfg = load_config()
    if not cfg or not cfg.get("api_key"):
        cfg = run_first_time_setup()

    env_os, _ = detect_environment()

    def refresh_home():
        mem = load_memory(cfg["user_name"])
        pal = get_palette(cfg.get("theme", "Cyan"))
        print_main_banner(
            version=LOCAL_VERSION,
            os_label=env_os,
            ram_str="",
            core_count=len(mem["core"]),
            chat_count=len(mem["chat"]),
            theme_name=cfg.get("theme", "Cyan")
        )
        return pal

    pal = refresh_home()
    check_github_update(pal)

    while True:
        try:
            user_name = cfg["user_name"]
            prompt = input(f"{pal['bold']}{user_name} > {pal['white']}")
            sys.stdout.write(pal["reset"])

            trimmed = prompt.strip()
            cmd = trimmed.lower()

            if not trimmed:
                continue

            if cmd in ("exit", "keluar"):
                print(f"\n{pal['accent']}Sesi ditutup dengan aman. Sampai jumpa lagi, {user_name}.{pal['reset']}\n")
                break

            if cmd == "clear":
                pal = refresh_home()
                continue

            if cmd == "menu":
                show_full_menu(pal)
                continue

            if cmd == "status":
                info = get_full_system_info()
                print(f"\n{pal['bold']}┌─ INFORMASI SISTEM LENGKAP ─────────────────┐{pal['reset']}")
                for line in info.splitlines():
                    print(f"  {pal['white']}{line}{pal['reset']}")
                print(f"{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}\n")
                continue

            if cmd == "setting":
                cfg = open_settings_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "memori":
                mem = load_memory(user_name)
                print(f"\n{pal['bold']}┌─ MEMORI INTI PENGGUNA ─────────────────────┐{pal['reset']}")
                for i, item in enumerate(mem["core"], 1):
                    print(f"  {pal['accent']}[{i}]{pal['white']} {item}{pal['reset']}")
                print(f"{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}")
                print(f"  {pal['gray']}Riwayat Percakapan Tersimpan: {len(mem['chat'])} pesan{pal['reset']}\n")
                continue

            if cmd == "update":
                perform_update(pal)
                continue

            if cmd == "reset":
                mem = load_memory(user_name)
                print(f"\n{pal['bold']}┌─ KONFIRMASI RESET DATA ────────────────────┐{pal['reset']}")
                print(f"{pal['bold']}│{pal['white']} Rincian yang akan dihapus:                 {pal['bold']}│{pal['reset']}")
                print(f"{pal['bold']}│{pal['accent']} - Riwayat Obrolan : {str(len(mem['chat']) + ' pesan').ljust(22)}{pal['bold']}│{pal['reset']}")
                print(f"{pal['bold']}│{pal['gray']} - Memori Inti     : Aman (Tidak dihapus)   {pal['bold']}│{pal['reset']}")
                print(f"{pal['bold']}│{pal['gray']} - Pengaturan Akun : Aman (Tidak dihapus)   {pal['bold']}│{pal['reset']}")
                print(f"{pal['bold']}└────────────────────────────────────────────┘{pal['reset']}")
                konf = input(f"{pal['accent']}Ketik 'RESET' untuk melanjutkan atau Enter untuk batal > {pal['white']}").strip()
                sys.stdout.write(pal["reset"])
                if konf == "RESET":
                    mem["chat"] = []
                    save_memory(mem)
                    print(f"{pal['accent']}[+] Riwayat obrolan berhasil dikosongkan.{pal['reset']}\n")
                else:
                    print(f"{pal['gray']}[*] Proses reset dibatalkan.{pal['reset']}\n")
                continue

            jawaban = process_chat_turn(trimmed, cfg, pal)
            print(f"\n{pal['bold']}NEXUS > {pal['white']}{jawaban}{pal['reset']}\n")

        except KeyboardInterrupt:
            print(f"\n{pal['accent']}Sesi dihentikan dengan aman.{pal['reset']}\n")
            break
        except RuntimeError as err_msg:
            print(f"\n{pal['accent']}[!] {err_msg}{pal['reset']}\n")
        except Exception:
            print(f"\n{pal['accent']}[!] Terjadi gangguan teknis sementara pada sistem. Silakan coba ulangi perintahmu.{pal['reset']}\n")

if __name__ == "__main__":
    main()
