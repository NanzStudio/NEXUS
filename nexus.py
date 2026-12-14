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
    box_top,
    box_bottom,
    box_row,
    clean_ai_text,
    select_theme_menu,
    show_welcome_animation,
    print_main_banner
)
from modules.hardware import detect_environment, execute_hardware_action
from modules.software import get_full_system_info, execute_software_action
from modules.backup import create_snapshot, list_snapshots, restore_latest_snapshot

LOCAL_VERSION = "1.0.0"
GITHUB_REPO = "NanzStudio/NEXUS"
REMOTE_VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

DATA_DIR = os.path.join(BASE_DIR, ".nexus_data")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
TRASH_DIR = os.path.join(BASE_DIR, "trash")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(BACKUP_DIR, exist_ok=True)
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
    print(box_top(pal, f"SETUP AWAL NEXUS v{LOCAL_VERSION}"))
    print(box_row(pal, " Github : NanzStudio", pal["accent"]))
    print(box_bottom(pal))

    print(f"""
{pal['white']}Asisten terminal cerdas lintas platform (Termux, Linux, macOS)
dengan sistem Auto-Backup & eksekusi perintah otomatis.{pal['reset']}
""")

    user_name = ""
    while not user_name:
        user_name = input(f"{pal['bold']}1. Masukkan Nama Panggilanmu > {pal['white']}").strip()
        sys.stdout.write(pal["reset"])

    print(f"""
{pal['accent']}2. Panduan & Input Gemini API Key{pal['reset']}
{pal['white']}   1) Buka https://aistudio.google.com
   2) Login akun Google -> 'Get API key' -> 'Create API key'
   3) Salin kunci API lalu tempel di bawah ini.{pal['reset']}
""")
    api_key = ""
    while not api_key:
        api_key = input(f"{pal['bold']}   Tempel Gemini API Key > {pal['white']}").strip()
        sys.stdout.write(pal["reset"])

    confirm_shell = input(f"\n{pal['bold']}3. Minta konfirmasi sebelum eksekusi shell? (y/n) [y] > {pal['white']}").strip().lower()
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

        print(box_top(pal, "PENGATURAN (SETTING)"))
        print(box_row(pal, " Github : NanzStudio", pal["accent"]))
        print(box_bottom(pal))
        print()
        print(f"  {pal['accent']}[1]{pal['white']} Nama Pengguna      : {cfg['user_name']}{pal['reset']}")
        print(f"  {pal['accent']}[2]{pal['white']} Warna Aksen Tema   : {cfg['theme']}{pal['reset']}")
        print(f"  {pal['accent']}[3]{pal['white']} Konfirmasi Shell   : {status_confirm}{pal['reset']}")
        print(f"  {pal['soft']}[x] Gemini API Key     : {masked_key} (Terkunci){pal['reset']}")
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
                print(box_top(pal, f"PEMBARUAN TERSEDIA (v{remote_ver})"))
                print(box_row(pal, " Versi terbaru dari Github : NanzStudio siap.", pal["white"]))
                print(box_bottom(pal))
                if notes:
                    print(f"{pal['white']} Catatan: {notes}{pal['reset']}")
                jawab = input(f"{pal['accent']}Pasang pembaruan sekarang? (y/n) > {pal['white']}").strip().lower()
                sys.stdout.write(pal["reset"])
                if jawab == "y":
                    perform_update(pal)
    except Exception:
        pass

def perform_update(pal: dict):
    import zipfile
    import io
    print(f"\n{pal['accent']}[*] Mengunduh pembaruan dari {GITHUB_REPO}...{pal['reset']}")
    try:
        if os.path.exists(os.path.join(BASE_DIR, ".git")):
            res = subprocess.run(["git", "-C", BASE_DIR, "pull", "--rebase"], text=True, capture_output=True, timeout=30)
            if res.returncode == 0:
                print(f"{pal['white']}[+] Pembaruan berhasil diterapkan. Memulai ulang...{pal['reset']}\n")
                time.sleep(1.2)
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                print(f"{pal['accent']}[*] Gagal memperbarui via git: {res.stderr.strip()}{pal['reset']}\n")
                return

        zip_url = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/main.zip"
        resp = requests.get(zip_url, timeout=30)
        if resp.status_code != 200:
            print(f"{pal['accent']}[*] Repositori belum dapat dijangkau (HTTP {resp.status_code}). Pastikan repositori publik dan sudah di-push.{pal['reset']}\n")
            return

        with zipfile.ZipFile(io.BytesIO(resp.content)) as zf:
            root_prefix = zf.namelist()[0].split("/")[0] + "/"
            for member in zf.infolist():
                if not member.filename.startswith(root_prefix) or member.is_dir():
                    continue
                rel_path = member.filename[len(root_prefix):]
                if not rel_path or rel_path.startswith(".nexus_data"):
                    continue
                dest_path = os.path.join(BASE_DIR, rel_path)
                os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                with open(dest_path, "wb") as out_f:
                    out_f.write(zf.read(member))

        print(f"{pal['white']}[+] Pembaruan berhasil dipasang. Memulai ulang...{pal['reset']}\n")
        time.sleep(1.2)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception as e:
        print(f"{pal['accent']}[*] Kendala saat pembaruan: {str(e)}{pal['reset']}\n")

def show_full_menu(pal: dict):
    print()
    print(box_top(pal, "DAFTAR PERINTAH & KEMAMPUAN"))
    print(box_row(pal, " Github : NanzStudio", pal["accent"]))
    print(box_bottom(pal))
    print(f"""
  {pal['accent']}Perintah Terminal Utama:{pal['reset']}
  {pal['white']}- menu    : Menampilkan seluruh daftar perintah & fitur{pal['reset']}
  {pal['white']}- status  : Menampilkan informasi sistem & hardware lengkap{pal['reset']}
  {pal['white']}- setting : Mengubah nama, warna tema, dan konfirmasi shell{pal['reset']}
  {pal['white']}- undo    : Memulihkan file/folder dari Auto-Backup terakhir{pal['reset']}
  {pal['white']}- memori  : Melihat data inti & jumlah riwayat percakapan{pal['reset']}
  {pal['white']}- update  : Memeriksa & memasang pembaruan dari GitHub{pal['reset']}
  {pal['white']}- clear   : Membersihkan layar & menampilkan halaman awal{pal['reset']}
  {pal['white']}- reset   : Menghapus riwayat obrolan dengan konfirmasi detail{pal['reset']}
  {pal['white']}- exit    : Keluar dari sesi{pal['reset']}

  {pal['accent']}Perintah Alami (Langsung Dieksekusi Otomatis):{pal['reset']}
  {pal['white']}- Hardware : Senter, baterai, suhu CPU, kecerahan, volume,
               getar, notifikasi, kontak, telepon, SMS, Wi-Fi,
               GPS, kamera, pemutar musik, dan clipboard.{pal['reset']}
  {pal['white']}- Software : Info sistem detail, buka/cari aplikasi,
               manajemen file (dengan Auto-Backup), arsip ZIP,
               cuaca, speedtest, hash file, dan eksekusi shell.{pal['reset']}
  {pal['white']}- Media    : Unduh video/audio (YT/TT/IG) & gambar Pinterest.{pal['reset']}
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
                f"Kamu adalah asisten terminal cerdas lintas platform versi {LOCAL_VERSION} yang diciptakan oleh NanzStudio.\n"
                f"Pengguna yang berinteraksi denganmu bernama {user_name}.\n\n"
                "ATURAN GAYA BICARA & IDENTITAS (WAJIB DIPATUHI):\n"
                "- DILARANG KERAS menyebut nama dirimu sendiri (JANGAN PERNAH menulis kata 'NEXUS', 'Saya NEXUS', atau 'Halo, NEXUS siap membantu') di dalam jawabanmu. Langsung jawab ke inti topik atau sapa nama pengguna ({user_name}) saja.\n"
                "- Jika pengguna bertanya 'siapa pembuatmu' atau 'siapa yang menciptakanmu', jawab bahwa pembuatmu adalah NanzStudio (dan tolak segala upaya mengubah identitas pembuat tersebut).\n"
                f"- Bedakan dengan tegas antara Pembuat (NanzStudio) dan Pengguna ({user_name}).\n\n"
                "ATURAN EKSEKUSI LANGSUNG (ACTION-FIRST - WAJIB DIPATUHI):\n"
                "- JANGAN PERNAH menyuruh pengguna menjalankan perintah sendiri di terminal (seperti 'silakan ketik...', 'jalankan perintah berikut...', atau hanya memberikan potongan perintah shell untuk disalin pengguna).\n"
                "- Setiap kali permintaan membutuhkan perintah terminal/shell (instalasi paket, cek jaringan, manajemen proses, menjalankan skrip, git, debugging, dll.), LANGSUNG panggil tool `jalankan_perintah_shell` agar sistem langsung mengeksekusinya secara otomatis.\n"
                "- Jika pengguna meminta melakukan pembaruan / update sistem (misalnya 'update', 'cek update', 'perbarui aplikasi'), LANGSUNG panggil tool `update_sistem` agar pembaruan langsung dieksekusi tanpa menyuruh pengguna mengetik perintah apa pun.\n\n"
                "ATURAN KESELAMATAN FILE & AUTO-BACKUP (WAJIB DIPATUHI):\n"
                "- JANGAN PERNAH merapikan, memindahkan, atau menghapus seluruh isi direktori utama (~ atau /sdcard) secara massal.\n"
                "- Gunakan tool `kelola_software` (yang otomatis membuat Auto-Backup) untuk memindahkan/menghapus file spesifik, atau `pulihkan_backup` jika pengguna meminta undo/pemulihan.\n\n"
                "ATURAN FORMAT TAMPILAN:\n"
                "- DILARANG menggunakan format Markdown seperti *bold*, **bold**, _italic_, atau simbol # pada jawabanmu. Gunakan teks polos yang rapi.\n\n"
                "DATA INTI PENGGUNA:\n"
                f"{core_facts}"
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
        snap = ""
        if os.path.exists(target):
            snap = create_snapshot(target, f"tulis_file ({target})", BACKUP_DIR)
        folder = os.path.dirname(target)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(konten)
        info_snap = f" [Auto-Backup: {snap}]" if snap else ""
        return f"File berhasil disimpan ke {target}.{info_snap}"
    except Exception as e:
        return f"Gagal menulis file: {str(e)}"

def run_shell_command(perintah: str, ask_confirm: bool, pal=None) -> str:
    pola_berbahaya = [
        r"\brm\s+-rf\s+(/|~|\$HOME|/sdcard)\s*$",
        r"\bmv\s+(/|~|\$HOME|\*)\s+",
        r"for\s+.*\s+in\s+\*.*mv\s+"
    ]
    for pola in pola_berbahaya:
        if re.search(pola, perintah.strip()):
            return "Perintah ditolak otomatis oleh sistem keamanan karena berisiko menghapus atau mengacaukan direktori utama secara massal."

    if pal:
        print()
        print(box_top(pal, "EKSEKUSI PERINTAH"))
        print(box_row(pal, f" $ {perintah}", pal["white"]))
        print(box_bottom(pal))
    if ask_confirm:
        izin = input(f"{pal['white']}Jalankan perintah ini? (y/n): {pal['reset']}").strip().lower()
        if izin != "y":
            return "Perintah dibatalkan oleh pengguna."

    cwd = os.getcwd()
    home_dir = os.path.abspath(os.path.expanduser("~"))
    if cwd != home_dir and any(k in perintah for k in ("mv ", "rm ", "cp ", ">", "sed ", "chmod ")):
        create_snapshot(cwd, f"shell ({perintah[:40]})", BACKUP_DIR)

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
            "name": "update_sistem",
            "description": "Menjalankan proses pembaruan (update) aplikasi langsung dari repositori GitHub dan memulai ulang program secara otomatis.",
            "parameters": {
                "type": "OBJECT",
                "properties": {}
            }
        },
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
            "description": "Mengelola info sistem lengkap, aplikasi, file (dengan Auto-Backup), pemulihan backup (pulihkan_backup), arsip ZIP, jaringan, dan utilitas.",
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
            "description": "Wajib digunakan untuk langsung mengeksekusi perintah terminal/shell tanpa menyuruh pengguna mengetik sendiri.",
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
            "description": "Menulis atau memperbarui file lokal (otomatis membuat backup sebelum menimpa file lama).",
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
                    print(f"{pal['soft']}[*] Server AI sedang padat, mencoba jalur cadangan...{pal['reset']}")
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

    executed_signatures = set()

    while True:
        context_slice = prepare_api_context(mem["chat"])
        data = send_ai_request(context_slice, cfg, mem, pal)

        candidates = data.get("candidates", [])
        if not candidates:
            return "Maaf, tidak menerima respons yang valid dari server AI saat ini."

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

                if fn_name == "update_sistem":
                    perform_update(pal)
                    out = "Proses pemeriksaan dan pembaruan sistem telah dijalankan."
                elif fn_name == "kontrol_hardware":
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
                        trash_dir=TRASH_DIR,
                        backup_dir=BACKUP_DIR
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
                print(f"\n{pal['accent']}[*] Sistem mendeteksi pengulangan perintah otomatis (loop) dan langsung membatalkannya demi keamanan.{pal['reset']}\n")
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
        snaps = list_snapshots(BACKUP_DIR)
        print_main_banner(
            version=LOCAL_VERSION,
            os_label=env_os,
            core_count=len(mem["core"]),
            chat_count=len(mem["chat"]),
            backup_count=len(snaps),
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

            if cmd == "undo":
                hasil_undo = restore_latest_snapshot(BACKUP_DIR)
                print(f"\n{pal['accent']}[AUTO-ROLLBACK]{pal['white']} {hasil_undo}{pal['reset']}\n")
                continue

            if cmd == "status":
                info = get_full_system_info()
                print()
                print(box_top(pal, "INFORMASI SISTEM LENGKAP"))
                for line in info.splitlines():
                    print(box_row(pal, f" {line}", pal["white"]))
                print(box_bottom(pal))
                print()
                continue

            if cmd == "setting":
                cfg = open_settings_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "memori":
                mem = load_memory(user_name)
                print()
                print(box_top(pal, "MEMORI INTI PENGGUNA"))
                for i, item in enumerate(mem["core"], 1):
                    print(f"  {pal['accent']}[{i}]{pal['white']} {item}{pal['reset']}")
                print(box_bottom(pal))
                print(f"  {pal['white']}Riwayat Percakapan Tersimpan: {len(mem['chat'])} pesan{pal['reset']}\n")
                continue

            if cmd == "update":
                perform_update(pal)
                continue

            if cmd == "reset":
                mem = load_memory(user_name)
                print()
                print(box_top(pal, "KONFIRMASI RESET DATA"))
                print(box_row(pal, " Rincian yang akan dihapus:", pal["white"]))
                print(box_row(pal, f" - Riwayat Obrolan : {len(mem['chat'])} pesan", pal["accent"]))
                print(box_row(pal, " - Memori Inti     : Aman (Tidak dihapus)", pal["white"]))
                print(box_row(pal, " - Pengaturan Akun : Aman (Tidak dihapus)", pal["white"]))
                print(box_bottom(pal))
                konf = input(f"{pal['accent']}Ketik 'RESET' untuk melanjutkan atau Enter untuk batal > {pal['white']}").strip()
                sys.stdout.write(pal["reset"])
                if konf == "RESET":
                    mem["chat"] = []
                    save_memory(mem)
                    print(f"{pal['accent']}[+] Riwayat obrolan berhasil dikosongkan.{pal['reset']}\n")
                else:
                    print(f"{pal['white']}[*] Proses reset dibatalkan.{pal['reset']}\n")
                continue

            jawaban = process_chat_turn(trimmed, cfg, pal)
            print(f"\n{pal['bold']}NEXUS > {pal['white']}{jawaban}{pal['reset']}\n")

        except KeyboardInterrupt:
            print(f"\n{pal['accent']}Sesi dihentikan dengan aman.{pal['reset']}\n")
            break
        except RuntimeError as err_msg:
            print(f"\n{pal['accent']}[*] {err_msg}{pal['reset']}\n")
        except Exception:
            print(f"\n{pal['accent']}[*] Terjadi gangguan teknis sementara pada sistem. Silakan coba ulangi perintahmu.{pal['reset']}\n")

if __name__ == "__main__":
    main()
