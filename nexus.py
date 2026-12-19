import os
import sys
import re
import io
import json
import time
import zipfile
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
    print_main_banner,
    wrap_text_for_term,
    log_info,
    log_warn,
    log_error,
    log_ok,
    GRAY,
    RED,
    YELLOW,
    GREEN,
    WHITE,
    RESET,
)
from modules.hardware import detect_environment, execute_hardware_action
from modules.software import get_full_system_info, execute_software_action
from modules.backup import create_snapshot, list_snapshots, restore_latest_snapshot
from modules.skills import (
    install_skill_from_url,
    list_skills,
    toggle_skill,
    remove_skill,
    get_active_skills_prompt,
)

LOCAL_VERSION = "1.1.0"
GITHUB_REPO = "NanzStudio/NEXUS"
REMOTE_VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

DATA_DIR = os.path.join(BASE_DIR, ".nexus_data")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
BACKUP_DIR = os.path.join(DATA_DIR, "backups")
SKILLS_DIR = os.path.join(DATA_DIR, "skills")
CMD_LOG_FILE = os.path.join(DATA_DIR, "command_history.log")
DOWNLOAD_DIR = os.path.join(BASE_DIR, "downloads")
TRASH_DIR = os.path.join(BASE_DIR, "trash")

for d in (DATA_DIR, BACKUP_DIR, SKILLS_DIR, DOWNLOAD_DIR, TRASH_DIR):
    os.makedirs(d, exist_ok=True)

AVAILABLE_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-2.5-flash",
    "gemini-2.5-pro",
]

AI_STYLES = {
    "Serius & Teliti": (
        "Berbicaralah dengan gaya serius, tenang, analitis, dan sangat teliti. "
        "Pecahkan masalah secara bertahap dan terstruktur, periksa potensi risiko "
        "sebelum bertindak, serta jelaskan alasan teknis dengan jelas dan ringkas."
    ),
    "Ringkas & Langsung": (
        "Berbicaralah dengan singkat, padat, langsung pada inti jawaban tanpa basa-basi."
    ),
    "Santai": (
        "Berbicaralah dengan santai namun tetap akurat dan jelas secara teknis."
    ),
}

DEFAULT_SETTINGS = {
    "user_name": "",
    "api_key": "",
    "theme": "Cyan",
    "shell_mode": "ask",        # "ask" | "auto" | "block"
    "detailed_log": True,       # True | False
    "ai_style": "Serius & Teliti",
    "ai_model": "gemini-3.5-flash-lite",
    "auto_backup": True,
    "shell_timeout": 120,
}

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            merged = dict(DEFAULT_SETTINGS)
            merged.update(data)
            # Migrasi dari confirm_shell lama ke shell_mode
            if "confirm_shell" in data and "shell_mode" not in data:
                merged["shell_mode"] = "ask" if data["confirm_shell"] else "auto"
            return merged
        except Exception:
            pass
    return None

def save_config(cfg: dict):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=2)

def append_cmd_log(status: str, cmd: str, detail: str = ""):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{ts}] [{status}] $ {cmd}"
    if detail:
        line += f" | {detail}"
    try:
        with open(CMD_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass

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
                core = data.get("core", []) or default_core
                chat = data.get("chat", [])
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
    print(box_top(pal, f"SETUP AWAL v{LOCAL_VERSION}"))
    print(box_row(pal, " Github : NanzStudio", pal["accent"]))
    print(box_bottom(pal))
    print()

    user_name = ""
    while not user_name:
        user_name = input(f"{pal['bold']}1. Masukkan Nama Panggilanmu > {WHITE}").strip()
        sys.stdout.write(RESET)

    print(f"\n{pal['accent']}2. Panduan Gemini API Key{RESET}")
    print(f"{GRAY}   Buka https://aistudio.google.com -> Get API key -> Create API key{RESET}")
    api_key = ""
    while not api_key:
        api_key = input(f"{pal['bold']}   Tempel Gemini API Key > {WHITE}").strip()
        sys.stdout.write(RESET)

    confirm = input(f"\n{pal['bold']}3. Konfirmasi sebelum eksekusi shell? (y/n) [y] > {WHITE}").strip().lower()
    sys.stdout.write(RESET)
    shell_mode = "auto" if confirm == "n" else "ask"

    input(f"\n{pal['accent']}Tekan Enter untuk memilih warna aksen...{RESET}")
    chosen_theme = select_theme_menu("Cyan")

    cfg = dict(DEFAULT_SETTINGS)
    cfg.update({
        "user_name": user_name,
        "api_key": api_key,
        "theme": chosen_theme,
        "shell_mode": shell_mode,
    })
    save_config(cfg)
    load_memory(user_name)
    show_welcome_animation(user_name, chosen_theme)
    return cfg

def open_skills_menu(cfg: dict):
    while True:
        pal = get_palette(cfg.get("theme", "Cyan"))
        clear_screen()
        skills = list_skills(SKILLS_DIR)
        print(box_top(pal, "AI SKILLS (REPO GITHUB)"))
        print(box_bottom(pal))
        print()

        if not skills:
            print(f"  {GRAY}Belum ada skill terpasang.{RESET}")
        else:
            for i, s in enumerate(skills, 1):
                st = f"{GREEN}[AKTIF]{RESET}" if s.get("enabled") else f"{YELLOW}[OFF]{RESET}"
                print(f"  {pal['accent']}[{i}]{RESET} {st} {WHITE}{s['name']}{RESET} {GRAY}({s.get('size', 0)} char){RESET}")

        print(f"""
  {pal['accent']}[a]{WHITE} Tambah Skill dari Repo GitHub (URL)
  {pal['accent']}[t]{WHITE} Aktif/Nonaktifkan Skill
  {pal['accent']}[d]{WHITE} Hapus Skill
  {pal['accent']}[0]{WHITE} Kembali
""")
        pilih = input(f"{pal['bold']}Pilih > {WHITE}").strip().lower()
        sys.stdout.write(RESET)

        if pilih == "a":
            url = input(f"{pal['accent']}Tempel URL Repo/File GitHub > {WHITE}").strip()
            sys.stdout.write(RESET)
            if url:
                custom = input(f"{GRAY}Nama skill (kosongkan untuk otomatis) > {WHITE}").strip()
                sys.stdout.write(RESET)
                log_info(f"Mengunduh skill dari {url}...")
                ok, msg = install_skill_from_url(SKILLS_DIR, url, custom)
                (log_ok if ok else log_error)(msg)
                time.sleep(1.5)
        elif pilih == "t" and skills:
            num = input(f"{pal['accent']}Nomor skill > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(skills):
                ok, msg = toggle_skill(SKILLS_DIR, skills[int(num) - 1]["name"])
                (log_ok if ok else log_error)(msg)
                time.sleep(1.0)
        elif pilih == "d" and skills:
            num = input(f"{pal['accent']}Nomor skill yang dihapus > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(skills):
                ok, msg = remove_skill(SKILLS_DIR, skills[int(num) - 1]["name"])
                (log_ok if ok else log_error)(msg)
                time.sleep(1.0)
        elif pilih == "0":
            return

def open_settings_menu(cfg: dict) -> dict:
    while True:
        pal = get_palette(cfg.get("theme", "Cyan"))
        clear_screen()
        mode_labels = {
            "ask": "Tanya Dulu (Aman)",
            "auto": "Otomatis Langsung",
            "block": "Blokir Semua Shell",
        }
        masked_key = cfg["api_key"][:6] + "••••••" + cfg["api_key"][-4:] if len(cfg["api_key"]) > 10 else "••••••"

        print(box_top(pal, "PENGATURAN LENGKAP"))
        print(box_row(pal, " Github : NanzStudio", pal["accent"]))
        print(box_bottom(pal))
        print()
        print(f"  {pal['accent']}[1]{WHITE} Nama Pengguna   : {cfg['user_name']}{RESET}")
        print(f"  {pal['accent']}[2]{WHITE} Warna Tema      : {cfg['theme']}{RESET}")
        print(f"  {pal['accent']}[3]{WHITE} Mode Shell      : {mode_labels.get(cfg.get('shell_mode', 'ask'))}{RESET}")
        print(f"  {pal['accent']}[4]{WHITE} Log Detail      : {'Aktif' if cfg.get('detailed_log', True) else 'Ringkas'}{RESET}")
        print(f"  {pal['accent']}[5]{WHITE} Gaya Respon AI  : {cfg.get('ai_style', 'Serius & Teliti')}{RESET}")
        print(f"  {pal['accent']}[6]{WHITE} Model AI        : {cfg.get('ai_model', AVAILABLE_MODELS[0])}{RESET}")
        print(f"  {pal['accent']}[7]{WHITE} Auto-Backup     : {'Aktif' if cfg.get('auto_backup', True) else 'Nonaktif'}{RESET}")
        print(f"  {pal['accent']}[8]{WHITE} Timeout Shell   : {cfg.get('shell_timeout', 120)} detik{RESET}")
        print(f"  {pal['accent']}[9]{WHITE} Kelola AI Skills ({len(list_skills(SKILLS_DIR))} terpasang){RESET}")
        print(f"  {GRAY}[k] Ganti API Key   : {masked_key}{RESET}")
        print(f"\n  {pal['accent']}[0]{WHITE} Kembali{RESET}\n")

        pilih = input(f"{pal['bold']}Pilih menu > {WHITE}").strip().lower()
        sys.stdout.write(RESET)

        if pilih == "1":
            nama_baru = input(f"{pal['accent']}Nama baru > {WHITE}").strip()
            sys.stdout.write(RESET)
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
                log_ok(f"Nama diperbarui menjadi {nama_baru}.")
                time.sleep(0.8)
        elif pilih == "2":
            cfg["theme"] = select_theme_menu(cfg.get("theme", "Cyan"))
            save_config(cfg)
        elif pilih == "3":
            order = ["ask", "auto", "block"]
            cur = cfg.get("shell_mode", "ask")
            cfg["shell_mode"] = order[(order.index(cur) + 1) % len(order)]
            save_config(cfg)
        elif pilih == "4":
            cfg["detailed_log"] = not cfg.get("detailed_log", True)
            save_config(cfg)
        elif pilih == "5":
            styles = list(AI_STYLES.keys())
            cur = cfg.get("ai_style", styles[0])
            cfg["ai_style"] = styles[(styles.index(cur) + 1) % len(styles)]
            save_config(cfg)
        elif pilih == "6":
            cur = cfg.get("ai_model", AVAILABLE_MODELS[0])
            idx = AVAILABLE_MODELS.index(cur) if cur in AVAILABLE_MODELS else 0
            cfg["ai_model"] = AVAILABLE_MODELS[(idx + 1) % len(AVAILABLE_MODELS)]
            save_config(cfg)
        elif pilih == "7":
            cfg["auto_backup"] = not cfg.get("auto_backup", True)
            save_config(cfg)
        elif pilih == "8":
            timeouts = [30, 60, 120, 300]
            cur = cfg.get("shell_timeout", 120)
            idx = timeouts.index(cur) if cur in timeouts else 2
            cfg["shell_timeout"] = timeouts[(idx + 1) % len(timeouts)]
            save_config(cfg)
        elif pilih == "9":
            open_skills_menu(cfg)
        elif pilih == "k":
            key_baru = input(f"{pal['accent']}Tempel Gemini API Key baru > {WHITE}").strip()
            sys.stdout.write(RESET)
            if key_baru:
                cfg["api_key"] = key_baru
                save_config(cfg)
                log_ok("API Key berhasil diperbarui.")
                time.sleep(0.8)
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
                log_warn(f"Pembaruan tersedia: v{remote_ver} (saat ini v{LOCAL_VERSION})")
                if notes:
                    print(f"{GRAY}Catatan: {notes}{RESET}")
                jawab = input(f"{pal['accent']}Pasang pembaruan sekarang? (y/n) > {WHITE}").strip().lower()
                sys.stdout.write(RESET)
                if jawab == "y":
                    perform_update(pal)
    except Exception:
        pass

def perform_update(pal: dict):
    log_info(f"Memeriksa pembaruan dari {GITHUB_REPO}...")
    try:
        if os.path.exists(os.path.join(BASE_DIR, ".git")):
            log_info("Menjalankan: git pull --rebase")
            res = subprocess.run(["git", "-C", BASE_DIR, "pull", "--rebase"], text=True, capture_output=True, timeout=30)
            if res.returncode == 0:
                log_ok("Pembaruan git berhasil. Memulai ulang...")
                time.sleep(1.0)
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                log_error(f"Gagal update via git: {res.stderr.strip()}")
                return

        zip_url = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/main.zip"
        log_info(f"Mengunduh arsip dari {zip_url}...")
        resp = requests.get(zip_url, timeout=30)
        if resp.status_code != 200:
            log_error(f"Repositori tidak dapat dijangkau (HTTP {resp.status_code}).")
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

        log_ok("Pembaruan berhasil dipasang. Memulai ulang...")
        time.sleep(1.0)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception as e:
        log_error(f"Kendala saat pembaruan: {str(e)}")

def show_full_menu(pal: dict):
    print()
    print(f"{pal['bold']}DAFTAR PERINTAH UTAMA{RESET}")
    print(f"{GRAY}{'─' * min(44, get_term_width() - 2)}{RESET}")
    cmds = [
        ("menu", "Tampilkan seluruh daftar perintah"),
        ("skills", "Kelola & pasang AI Skill dari repo GitHub"),
        ("status", "Informasi sistem, RAM, CPU & suhu"),
        ("setting", "Ubah seluruh pengaturan aplikasi & AI"),
        ("log", "Riwayat 30 eksekusi perintah terakhir"),
        ("backup", "Daftar snapshot Auto-Backup tersimpan"),
        ("undo", "Pulihkan file dari Auto-Backup terakhir"),
        ("memori", "Lihat memori inti & jumlah riwayat"),
        ("update", "Perbarui aplikasi dari GitHub"),
        ("clear", "Bersihkan layar & tampilkan banner"),
        ("reset", "Hapus riwayat obrolan"),
        ("exit", "Keluar dari sesi"),
    ]
    for k, v in cmds:
        print(f"  {pal['accent']}{k:<8}{RESET} : {WHITE}{v}{RESET}")
    print()

def get_term_width() -> int:
    import shutil
    return max(32, shutil.get_terminal_size((48, 24)).columns)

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
    style_desc = AI_STYLES.get(cfg.get("ai_style", "Serius & Teliti"), AI_STYLES["Serius & Teliti"])
    skills_block = get_active_skills_prompt(SKILLS_DIR)

    return {
        "parts": [{
            "text": (
                f"Kamu adalah asisten terminal cerdas lintas platform versi {LOCAL_VERSION} yang diciptakan oleh NanzStudio.\n"
                f"Pengguna yang berinteraksi denganmu bernama {user_name}.\n\n"
                "GAYA KOMUNIKASI:\n"
                f"- {style_desc}\n"
                "- DILARANG KERAS menyebut nama dirimu sendiri (jangan pernah menulis 'NEXUS', 'Saya NEXUS', atau 'Halo, NEXUS siap membantu'). Cukup sapa nama pengguna jika perlu atau langsung jawab ke inti pembahasan.\n"
                "- Jika pengguna bertanya siapa pembuatmu, jawab bahwa pembuatmu adalah NanzStudio.\n"
                "- DILARANG menggunakan format Markdown seperti *bold*, **bold**, _italic_, atau simbol # pada jawabanmu. Gunakan teks polos dengan baris yang rapi dan mudah dibaca di terminal.\n\n"
                "ATURAN KETAT EKSEKUSI PERINTAH (WAJIB DIPATUHI):\n"
                "- JANGAN PERNAH langsung menjalankan `jalankan_perintah_shell`, `tulis_file`, `kontrol_hardware`, `update_sistem`, atau aksi pengubah sistem lainnya jika pengguna HANYA bertanya, berdiskusi, meminta pendapat, atau belum memberi perintah eksplisit.\n"
                "- Jalankan tool eksekusi HANYA ketika pengguna benar-benar menyuruh secara jelas (contoh: 'jalankan...', 'eksekusi...', 'install...', 'buat file...', 'hapus...', 'update sekarang').\n"
                "- Jika permintaan masih ambigu atau berisiko, jelaskan rencana tindakan secara singkat dan minta persetujuan pengguna terlebih dahulu.\n\n"
                "ATURAN KESELAMATAN FILE:\n"
                "- DILARANG memodifikasi atau menghapus isi direktori utama (~ atau /sdcard) secara massal.\n\n"
                "DATA INTI PENGGUNA:\n"
                f"{core_facts}"
                f"{skills_block}"
            )
        }]
    }

def download_media(url: str, tipe: str = "video", pal=None) -> str:
    log_info(f"Mengunduh media ({tipe}): {url}")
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
            log_error(f"Unduhan gagal (exit code {res.returncode}).")
            return "Gagal mengunduh media. Pastikan tautan valid dan publik."
        kandidat = [os.path.join(DOWNLOAD_DIR, f) for f in os.listdir(DOWNLOAD_DIR) if str(ts) in f]
        if kandidat:
            log_ok(f"Tersimpan di: {kandidat[0]}")
            return f"Media berhasil diunduh dan disimpan di: {kandidat[0]}"
        log_warn("Proses selesai tetapi file tidak ditemukan.")
        return "Proses unduh selesai, namun file tidak ditemukan di folder unduhan."
    except Exception as e:
        log_error(f"Kendala unduh: {str(e)}")
        return f"Kendala pada pengunduh media: {str(e)}"

def cari_gambar_pinterest(kata_kunci: str, pal=None) -> str:
    log_info(f"Mencari gambar: {kata_kunci}")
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
                    log_ok(f"Gambar tersimpan: {file_path}")
                    return f"Gambar ditemukan dan disimpan di: {file_path}"
            except Exception:
                continue
        log_warn(f"Gambar tidak ditemukan untuk '{kata_kunci}'.")
        return f"Tidak menemukan gambar yang cocok untuk '{kata_kunci}'."
    except Exception as e:
        log_error(f"Kendala pencarian gambar: {str(e)}")
        return f"Kendala saat mencari gambar: {str(e)}"

def read_local_file(path_file: str, cfg: dict) -> str:
    target = os.path.expanduser(path_file)
    if cfg.get("detailed_log", True):
        log_info(f"Membaca file: {target}")
    if not os.path.exists(target):
        log_error(f"File tidak ditemukan: {target}")
        return f"File '{target}' tidak ditemukan."
    try:
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            isi = f.read()
        if len(isi) > 12000:
            log_warn("File besar, bagian tengah dipotong.")
            isi = isi[:6000] + "\n...[bagian tengah dipotong]...\n" + isi[-6000:]
        return f"Isi file {target}:\n{isi}" if isi else f"File {target} kosong."
    except Exception as e:
        log_error(f"Gagal membaca file: {str(e)}")
        return f"Gagal membaca file: {str(e)}"

def write_local_file(path_file: str, konten: str, cfg: dict, pal=None) -> str:
    target = os.path.expanduser(path_file)
    detailed = cfg.get("detailed_log", True)
    shell_mode = cfg.get("shell_mode", "ask")

    if detailed:
        log_info(f"Permintaan tulis file: {target} ({len(konten)} karakter)")

    if shell_mode == "block":
        log_warn("Penulisan file diblokir oleh pengaturan Mode Shell.")
        return "Penulisan file diblokir oleh pengaturan pengguna."

    if shell_mode == "ask":
        log_warn(f"Menunggu izin menulis ke: {target}")
        izin = input(f"{pal['accent']}Izinkan menulis/mengubah file ini? (y/n): {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if izin != "y":
            log_warn("Penulisan file dibatalkan oleh pengguna.")
            return "Penulisan file dibatalkan oleh pengguna."
    try:
        snap = ""
        if cfg.get("auto_backup", True) and os.path.exists(target):
            snap = create_snapshot(target, f"tulis_file ({target})", BACKUP_DIR)
            if snap and detailed:
                log_info(f"Auto-Backup dibuat: {snap}")
        folder = os.path.dirname(target)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(konten)
        log_ok(f"File tersimpan: {target}")
        info_snap = f" [Auto-Backup: {snap}]" if snap else ""
        return f"File berhasil disimpan ke {target}.{info_snap}"
    except Exception as e:
        log_error(f"Gagal menulis file: {str(e)}")
        return f"Gagal menulis file: {str(e)}"

def run_shell_command(perintah: str, cfg: dict, pal=None) -> str:
    detailed = cfg.get("detailed_log", True)
    shell_mode = cfg.get("shell_mode", "ask")
    timeout_sec = int(cfg.get("shell_timeout", 120))

    pola_berbahaya = [
        r"\brm\s+-rf\s+(/|~|\$HOME|/sdcard)\s*$",
        r"\bmv\s+(/|~|\$HOME|\*)\s+",
        r"for\s+.*\s+in\s+\*.*mv\s+"
    ]
    for pola in pola_berbahaya:
        if re.search(pola, perintah.strip()):
            log_error("Perintah ditolak otomatis karena berisiko merusak direktori utama.")
            append_cmd_log("BLOCKED", perintah, "pola berbahaya")
            return "Perintah ditolak otomatis oleh sistem keamanan karena berisiko menghapus atau mengacaukan direktori utama secara massal."

    if shell_mode == "block":
        log_warn("Eksekusi shell diblokir oleh pengaturan.")
        append_cmd_log("BLOCKED", perintah, "shell_mode=block")
        return "Eksekusi perintah shell dinonaktifkan di pengaturan."

    # Tampilan tanpa border agar perintah panjang tidak terpotong
    print()
    print(f"{pal['accent']}EKSEKUSI PERINTAH{RESET}")
    print(f"{WHITE}$ {perintah}{RESET}")
    if detailed:
        log_info(f"Direktori: {os.getcwd()} | Timeout: {timeout_sec}s | Mode: {shell_mode}")

    if shell_mode == "ask":
        log_warn("Menunggu konfirmasi pengguna sebelum eksekusi...")
        izin = input(f"{pal['accent']}Jalankan perintah ini? (y/n): {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if izin != "y":
            log_warn("Eksekusi dibatalkan oleh pengguna.")
            append_cmd_log("CANCELLED", perintah)
            return "Perintah dibatalkan oleh pengguna."

    cwd = os.getcwd()
    home_dir = os.path.abspath(os.path.expanduser("~"))
    if cfg.get("auto_backup", True) and cwd != home_dir and any(k in perintah for k in ("mv ", "rm ", "cp ", ">", "sed ", "chmod ")):
        snap = create_snapshot(cwd, f"shell ({perintah[:40]})", BACKUP_DIR)
        if snap and detailed:
            log_info(f"Snapshot Auto-Backup dibuat: {snap}")

    start_t = time.time()
    if detailed:
        log_info("Proses berjalan...")

    try:
        res = subprocess.run(perintah, shell=True, text=True, capture_output=True, timeout=timeout_sec)
        elapsed = time.time() - start_t
        stdout_txt = res.stdout.strip()
        stderr_txt = res.stderr.strip()

        if stdout_txt:
            if detailed:
                log_info("Output:")
            print(f"{GRAY}{stdout_txt}{RESET}")
        if stderr_txt:
            if res.returncode != 0:
                log_error("Detail Error (stderr):")
                print(f"{RED}{stderr_txt}{RESET}")
            else:
                log_warn("Peringatan/Stderr:")
                print(f"{YELLOW}{stderr_txt}{RESET}")

        if res.returncode == 0:
            log_ok(f"Selesai (exit code: 0 | waktu: {elapsed:.2f}s)")
            append_cmd_log("OK", perintah, f"exit=0 time={elapsed:.2f}s")
        else:
            log_error(f"Gagal (exit code: {res.returncode} | waktu: {elapsed:.2f}s)")
            append_cmd_log("ERROR", perintah, f"exit={res.returncode} time={elapsed:.2f}s")
        print()

        out = (stdout_txt + ("\n" + stderr_txt if stderr_txt else "")).strip()
        if len(out) > 8000:
            out = out[:4000] + "\n...[dipotong]...\n" + out[-4000:]
        return f"Exit code: {res.returncode}\nOutput:\n{out}" if out else f"Selesai (exit code: {res.returncode})."
    except subprocess.TimeoutExpired:
        log_error(f"Perintah dihentikan: melebihi batas waktu {timeout_sec} detik.")
        append_cmd_log("TIMEOUT", perintah, f">{timeout_sec}s")
        return f"Perintah dihentikan karena melebihi batas waktu tunggu {timeout_sec} detik."
    except Exception as e:
        log_error(f"Kendala eksekusi: {str(e)}")
        append_cmd_log("EXCEPTION", perintah, str(e))
        return f"Kendala saat menjalankan perintah: {str(e)}"

TOOLS = [{
    "functionDeclarations": [
        {
            "name": "update_sistem",
            "description": "Menjalankan proses pembaruan aplikasi dari GitHub. Gunakan HANYA jika pengguna meminta update secara eksplisit.",
            "parameters": {"type": "OBJECT", "properties": {}}
        },
        {
            "name": "kontrol_hardware",
            "description": "Mengontrol fitur hardware & sensor perangkat. Gunakan HANYA jika pengguna meminta aksi hardware secara eksplisit.",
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
            "description": "Mengelola info sistem, aplikasi, file, Auto-Backup (pulihkan_backup), arsip ZIP, jaringan, dan utilitas.",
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
            "description": "Mengunduh video atau audio (MP3) dari tautan URL.",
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
            "description": "Mencari dan mengunduh gambar dari Pinterest.",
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
            "description": "Menjalankan perintah terminal/shell. JANGAN panggil kecuali pengguna benar-benar menyuruh menjalankan perintah secara eksplisit.",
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
            "description": "Menulis atau memperbarui file lokal (otomatis backup jika aktif).",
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
            "description": "Menyimpan fakta penting tentang pengguna ke memori inti.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "fakta_baru": {"type": "STRING", "description": "Kalimat fakta penting"}
                },
                "required": ["fakta_baru"]
            }
        }
    ]
}]

def send_ai_request(contents: list, cfg: dict, mem: dict, pal: dict):
    primary_model = cfg.get("ai_model", AVAILABLE_MODELS[0])
    fallback_models = [m for m in AVAILABLE_MODELS if m != primary_model]
    attempts = [(primary_model, 1), (primary_model, 2)]
    for fb in fallback_models[:1]:
        attempts.append((fb, 2))

    payload = {
        "systemInstruction": build_system_instruction(cfg, mem),
        "contents": contents,
        "tools": TOOLS,
        "generationConfig": {"temperature": 0.2}
    }

    for idx, (model_name, delay) in enumerate(attempts):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={cfg['api_key']}"
        if cfg.get("detailed_log", True):
            log_info(f"Menghubungi AI ({model_name})...")
        try:
            res = requests.post(url, json=payload, timeout=90)
            if res.status_code == 200:
                return res.json()
            if res.status_code in (400, 401, 403):
                raise RuntimeError("Kunci API AI tidak valid atau ditolak. Periksa di menu 'setting'.")
            if res.status_code in (429, 500, 502, 503, 504):
                if idx < len(attempts) - 1:
                    log_warn(f"Server AI padat (HTTP {res.status_code}), mencoba jalur cadangan...")
                    time.sleep(delay)
                    continue
                raise RuntimeError("Server AI sedang padat sementara. Coba lagi beberapa saat.")
            raise RuntimeError(f"Gangguan layanan AI (Kode {res.status_code}).")
        except requests.exceptions.ConnectionError:
            if idx < len(attempts) - 1:
                log_warn("Koneksi terputus, mencoba ulang...")
                time.sleep(delay)
                continue
            raise RuntimeError("Koneksi internet terputus atau tidak stabil.")
        except requests.exceptions.Timeout:
            if idx < len(attempts) - 1:
                log_warn("Koneksi timeout, mencoba ulang...")
                time.sleep(delay)
                continue
            raise RuntimeError("Waktu koneksi ke server AI habis (timeout).")

def process_chat_turn(prompt_text: str, cfg: dict, pal: dict) -> str:
    user_name = cfg["user_name"]
    mem = load_memory(user_name)

    mem["chat"].append({"role": "user", "parts": [{"text": prompt_text}]})
    save_memory(mem)

    executed_signatures = set()

    while True:
        context_slice = prepare_api_context(mem["chat"])
        data = send_ai_request(context_slice, cfg, mem, pal)

        candidates = data.get("candidates", [])
        if not candidates:
            return "Tidak menerima respons valid dari server AI."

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
                    out = "Proses pembaruan sistem telah dijalankan."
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
                    out = run_shell_command(args.get("perintah", ""), cfg, pal=pal)
                elif fn_name == "baca_file":
                    out = read_local_file(args.get("path_file", ""), cfg)
                elif fn_name == "tulis_file":
                    out = write_local_file(args.get("path_file", ""), args.get("konten", ""), cfg, pal=pal)
                elif fn_name == "simpan_memori_inti":
                    fakta = args.get("fakta_baru", "").strip()
                    lower_fakta = fakta.lower()
                    if any(k in lower_fakta for k in ["pembuat", "pencipta", "developer", "creator", "author"]):
                        out = "Identitas pembuat (NanzStudio) bersifat permanen."
                    elif fakta and fakta not in mem["core"]:
                        mem["core"].append(fakta)
                        save_memory(mem)
                        log_info(f"Memori baru disimpan: {fakta}")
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
                log_warn("Pengulangan perintah otomatis (loop) terdeteksi dan dihentikan.")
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
        skills = list_skills(SKILLS_DIR)
        print_main_banner(
            version=LOCAL_VERSION,
            os_label=env_os,
            core_count=len(mem["core"]),
            skill_count=len(skills),
            backup_count=len(snaps),
            theme_name=cfg.get("theme", "Cyan")
        )
        return pal

    pal = refresh_home()
    check_github_update(pal)

    while True:
        try:
            user_name = cfg["user_name"]
            prompt = input(f"{pal['bold']}{user_name} > {WHITE}")
            sys.stdout.write(RESET)

            trimmed = prompt.strip()
            cmd = trimmed.lower()

            if not trimmed:
                continue

            if cmd in ("exit", "keluar"):
                log_info(f"Sesi ditutup dengan aman. Sampai jumpa, {user_name}.")
                break

            if cmd == "clear":
                pal = refresh_home()
                continue

            if cmd == "menu":
                show_full_menu(pal)
                continue

            if cmd == "skills":
                open_skills_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "log":
                print()
                if not os.path.exists(CMD_LOG_FILE):
                    log_info("Belum ada riwayat log perintah.")
                else:
                    with open(CMD_LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
                        lines = f.readlines()[-30:]
                    print(f"{pal['bold']}RIWAYAT LOG PERINTAH (30 TERAKHIR){RESET}")
                    for ln in lines:
                        ln = ln.rstrip("\n")
                        if "[ERROR]" in ln or "[TIMEOUT]" in ln or "[EXCEPTION]" in ln or "[BLOCKED]" in ln:
                            print(f"{RED}{ln}{RESET}")
                        elif "[WARN]" in ln or "[CANCELLED]" in ln:
                            print(f"{YELLOW}{ln}{RESET}")
                        elif "[OK]" in ln:
                            print(f"{GREEN}{ln}{RESET}")
                        else:
                            print(f"{GRAY}{ln}{RESET}")
                print()
                continue

            if cmd == "backup":
                snaps = list_snapshots(BACKUP_DIR)
                print()
                if not snaps:
                    log_info("Belum ada snapshot Auto-Backup.")
                else:
                    print(f"{pal['bold']}DAFTAR AUTO-BACKUP ({len(snaps)}){RESET}")
                    for i, s in enumerate(snaps, 1):
                        print(f"  {pal['accent']}[{i}]{RESET} {WHITE}{s['timestamp']}{RESET} | {GRAY}{s['action']}{RESET}")
                print()
                continue

            if cmd == "undo":
                hasil_undo = restore_latest_snapshot(BACKUP_DIR)
                log_ok(hasil_undo)
                print()
                continue

            if cmd == "status":
                info = get_full_system_info()
                print()
                print(f"{pal['bold']}INFORMASI SISTEM LENGKAP{RESET}")
                for line in info.splitlines():
                    print(f"  {WHITE}{line}{RESET}")
                print()
                continue

            if cmd == "setting":
                cfg = open_settings_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "memori":
                mem = load_memory(user_name)
                print()
                print(f"{pal['bold']}MEMORI INTI PENGGUNA{RESET}")
                for i, item in enumerate(mem["core"], 1):
                    print(f"  {pal['accent']}[{i}]{RESET} {WHITE}{item}{RESET}")
                print(f"  {GRAY}Riwayat Obrolan: {len(mem['chat'])} pesan{RESET}\n")
                continue

            if cmd == "update":
                perform_update(pal)
                continue

            if cmd == "reset":
                mem = load_memory(user_name)
                log_warn(f"Akan menghapus {len(mem['chat'])} pesan riwayat obrolan. Memori inti & pengaturan tetap aman.")
                konf = input(f"{pal['accent']}Ketik 'RESET' untuk konfirmasi atau Enter untuk batal > {WHITE}").strip()
                sys.stdout.write(RESET)
                if konf == "RESET":
                    mem["chat"] = []
                    save_memory(mem)
                    log_ok("Riwayat obrolan berhasil dikosongkan.")
                else:
                    log_info("Proses reset dibatalkan.")
                print()
                continue

            jawaban = process_chat_turn(trimmed, cfg, pal)
            wrapped = wrap_text_for_term(jawaban, indent="")
            print(f"\n{pal['bold']}Jawaban:{RESET}\n{WHITE}{wrapped}{RESET}\n")

        except KeyboardInterrupt:
            log_warn("Sesi dihentikan dengan aman.")
            break
        except RuntimeError as err_msg:
            log_error(str(err_msg))
            print()
        except Exception as e:
            log_error(f"Gangguan teknis: {str(e)}")
            print()

if __name__ == "__main__":
    main()
