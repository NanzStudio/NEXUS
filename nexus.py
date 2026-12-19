import os
import sys
import re
import io
import json
import time
import hashlib
import zipfile
import getpass
import urllib.parse
import subprocess
import requests

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from modules.ui import (
    get_palette,
    get_term_width,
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

LOCAL_VERSION = "1.2.1"
GITHUB_REPO = "NanzStudio/NEXUS"
REMOTE_VERSION_URL = f"https://raw.githubusercontent.com/{GITHUB_REPO}/main/version.json"

DATA_DIR = os.path.join(BASE_DIR, ".nexus_data")
CONFIG_FILE = os.path.join(DATA_DIR, "config.json")
MEMORY_FILE = os.path.join(DATA_DIR, "memory.json")
NOTES_FILE = os.path.join(DATA_DIR, "notes.json")
TODO_FILE = os.path.join(DATA_DIR, "todo.json")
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

USER_ROLES = [
    "Umum",
    "Pelajar / Mahasiswa",
    "Pengembang Perangkat Lunak",
    "Administrator Sistem",
]

AI_STYLES = {
    "Formal & Teliti": (
        "Gunakan Bahasa Indonesia yang formal, profesional, tenang, analitis, dan sangat teliti. "
        "Susun penjelasan secara terstruktur, periksa potensi risiko sebelum bertindak, "
        "serta hindari bahasa yang terlalu santai."
    ),
    "Ringkas & Profesional": (
        "Gunakan Bahasa Indonesia yang formal, singkat, padat, dan langsung pada inti permasalahan."
    ),
    "Edukasi & Mendalam": (
        "Gunakan Bahasa Indonesia yang formal dan jelas dengan penjelasan bertahap yang mudah dipahami."
    ),
}

DEFAULT_SETTINGS = {
    "user_name": "",
    "user_role": "Umum",
    "api_key": "",
    "pin_hash": "",
    "theme": "Cyan",
    "shell_mode": "ask",        # "ask" | "auto" | "block"
    "detailed_log": True,       # True | False
    "ai_style": "Formal & Teliti",
    "ai_model": "gemini-3.5-flash-lite",
    "auto_backup": True,
    "shell_timeout": 120,
}

def _hash_pin(pin: str) -> str:
    return hashlib.sha256(pin.encode("utf-8")).hexdigest()

def load_json_file(path: str, default):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return default

def save_json_file(path: str, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def load_config():
    if os.path.exists(CONFIG_FILE):
        data = load_json_file(CONFIG_FILE, {})
        if isinstance(data, dict) and data:
            merged = dict(DEFAULT_SETTINGS)
            merged.update(data)
            if "confirm_shell" in data and "shell_mode" not in data:
                merged["shell_mode"] = "ask" if data["confirm_shell"] else "auto"
            return merged
    return None

def save_config(cfg: dict):
    save_json_file(CONFIG_FILE, cfg)

def append_cmd_log(status: str, cmd: str, detail: str = ""):
    ts = time.strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{ts}] [{status}] $ {cmd}"
    if detail:
        entry += f" | {detail}"
    try:
        with open(CMD_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass

def load_memory(user_name: str, user_role: str = "Umum"):
    env_os, is_root = detect_environment()
    default_core = [
        f"Nama pengguna aktif adalah {user_name}.",
        f"Peran pengguna adalah {user_role}.",
        f"Lingkungan sistem operasi adalah {env_os} ({'Rooted' if is_root else 'Non-Root'})."
    ]
    data = load_json_file(MEMORY_FILE, None)
    if isinstance(data, dict):
        core = data.get("core", []) or default_core
        chat = data.get("chat", [])
        return {"core": core, "chat": chat}
    mem = {"core": default_core, "chat": []}
    save_json_file(MEMORY_FILE, mem)
    return mem

def save_memory(mem: dict):
    save_json_file(MEMORY_FILE, mem)

def run_first_time_setup() -> dict:
    pal = get_palette("Cyan")
    clear_screen()
    print(box_top(pal, f"REGISTRASI PENGGUNA BARU v{LOCAL_VERSION}"))
    print(box_row(pal, " Github : NanzStudio", pal["accent"]))
    print(box_bottom(pal))
    print()
    print(wrap_text_for_term(
        "Selamat datang di pengaturan awal. Silakan lengkapi profil singkat "
        "berikut agar layanan dapat menyesuaikan kebutuhan kerja Anda dengan tepat."
    ))
    print()

    user_name = ""
    while not user_name:
        user_name = input(f"{pal['bold']}1. Nama Panggilan Anda > {WHITE}").strip()
        sys.stdout.write(RESET)

    print(f"\n{pal['accent']}2. Pilih Profil Peran Anda:{RESET}")
    for i, r in enumerate(USER_ROLES, 1):
        print(f"   {pal['accent']}[{i}]{WHITE} {r}{RESET}")
    role_in = input(f"{pal['bold']}   Pilih nomor [1-{len(USER_ROLES)}] (default 1) > {WHITE}").strip()
    sys.stdout.write(RESET)
    user_role = USER_ROLES[int(role_in) - 1] if role_in.isdigit() and 1 <= int(role_in) <= len(USER_ROLES) else USER_ROLES[0]

    print(f"\n{pal['accent']}3. Kunci API Gemini (Google AI Studio){RESET}")
    print(f"{GRAY}   a. Buka https://aistudio.google.com melalui peramban{RESET}")
    print(f"{GRAY}   b. Masuk dengan akun Google, pilih 'Get API key' > 'Create API key'{RESET}")
    print(f"{GRAY}   c. Salin kunci API lalu tempelkan di bawah ini{RESET}")
    api_key = ""
    while len(api_key) < 10:
        api_key = input(f"{pal['bold']}   Tempel Kunci API > {WHITE}").strip()
        sys.stdout.write(RESET)
        if len(api_key) < 10:
            log_warn("Format kunci API terlalu pendek. Silakan periksa kembali.")

    print(f"\n{pal['accent']}4. Kebijakan Konfirmasi Perintah Terminal{RESET}")
    print(f"   {pal['accent']}[1]{WHITE} Tanya Dulu (Direkomendasikan){RESET}")
    print(f"   {pal['accent']}[2]{WHITE} Otomatis Tanpa Konfirmasi{RESET}")
    print(f"   {pal['accent']}[3]{WHITE} Blokir Semua Perintah Terminal{RESET}")
    m_in = input(f"{pal['bold']}   Pilih nomor [1-3] (default 1) > {WHITE}").strip()
    sys.stdout.write(RESET)
    shell_mode = {"2": "auto", "3": "block"}.get(m_in, "ask")

    pin_raw = getpass.getpass(f"\n{pal['bold']}5. Buat PIN Keamanan (opsional, Enter untuk lewati) > {RESET}").strip()
    pin_hash = _hash_pin(pin_raw) if pin_raw else ""

    input(f"\n{pal['accent']}Tekan Enter untuk memilih warna aksen antarmuka...{RESET}")
    chosen_theme = select_theme_menu("Cyan")

    cfg = dict(DEFAULT_SETTINGS)
    cfg.update({
        "user_name": user_name,
        "user_role": user_role,
        "api_key": api_key,
        "pin_hash": pin_hash,
        "theme": chosen_theme,
        "shell_mode": shell_mode,
    })
    save_config(cfg)
    load_memory(user_name, user_role)
    show_welcome_animation(user_name, user_role, chosen_theme)
    return cfg

def verify_login_pin(cfg: dict) -> bool:
    pin_hash = cfg.get("pin_hash", "")
    if not pin_hash:
        return True
    pal = get_palette(cfg.get("theme", "Cyan"))
    clear_screen()
    print(box_top(pal, "AUTENTIKASI PENGGUNA"))
    print(box_row(pal, f" Pengguna : {cfg.get('user_name', '-')}", WHITE))
    print(box_bottom(pal))
    print()
    for attempt in range(3):
        pin_in = getpass.getpass(f"{pal['bold']}Masukkan PIN Keamanan > {RESET}").strip()
        if _hash_pin(pin_in) == pin_hash:
            log_ok("Autentikasi berhasil.")
            time.sleep(0.5)
            return True
        log_error(f"PIN tidak sesuai. Sisa percobaan: {2 - attempt}")
    return False

def open_notes_menu(cfg: dict):
    pal = get_palette(cfg.get("theme", "Cyan"))
    while True:
        clear_screen()
        notes = load_json_file(NOTES_FILE, [])
        print(box_top(pal, "CATATAN LOKAL"))
        print(box_bottom(pal))
        print()
        if not notes:
            print(f"  {GRAY}Belum ada catatan tersimpan.{RESET}")
        else:
            for i, n in enumerate(notes, 1):
                print(f"  {pal['accent']}[{i}]{WHITE} {n['title']}{RESET} {GRAY}({n['time']}){RESET}")
                print(f"      {GRAY}{n['content']}{RESET}")
        print(f"\n  {pal['accent']}[a]{WHITE} Tambah Catatan  {pal['accent']}[d]{WHITE} Hapus  {pal['accent']}[0]{WHITE} Kembali\n")
        p = input(f"{pal['bold']}Pilih > {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if p == "a":
            title = input(f"{pal['accent']}Judul > {WHITE}").strip()
            content = input(f"{pal['accent']}Isi catatan > {WHITE}").strip()
            sys.stdout.write(RESET)
            if title and content:
                notes.append({"title": title, "content": content, "time": time.strftime("%Y-%m-%d %H:%M")})
                save_json_file(NOTES_FILE, notes)
                log_ok("Catatan berhasil disimpan.")
                time.sleep(0.8)
        elif p == "d" and notes:
            num = input(f"{pal['accent']}Nomor catatan yang dihapus > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(notes):
                notes.pop(int(num) - 1)
                save_json_file(NOTES_FILE, notes)
                log_ok("Catatan telah dihapus.")
                time.sleep(0.8)
        elif p == "0":
            return

def open_todo_menu(cfg: dict):
    pal = get_palette(cfg.get("theme", "Cyan"))
    while True:
        clear_screen()
        todos = load_json_file(TODO_FILE, [])
        print(box_top(pal, "DAFTAR TUGAS HARIAN"))
        print(box_bottom(pal))
        print()
        if not todos:
            print(f"  {GRAY}Belum ada tugas terdaftar.{RESET}")
        else:
            for i, t in enumerate(todos, 1):
                mark = f"{GREEN}[SELESAI]{RESET}" if t.get("done") else f"{YELLOW}[AKTIF]{RESET}"
                print(f"  {pal['accent']}[{i}]{RESET} {mark} {WHITE}{t['task']}{RESET}")
        print(f"\n  {pal['accent']}[a]{WHITE} Tambah  {pal['accent']}[t]{WHITE} Ubah Status  {pal['accent']}[d]{WHITE} Hapus  {pal['accent']}[0]{WHITE} Kembali\n")
        p = input(f"{pal['bold']}Pilih > {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if p == "a":
            task = input(f"{pal['accent']}Deskripsi tugas > {WHITE}").strip()
            sys.stdout.write(RESET)
            if task:
                todos.append({"task": task, "done": False})
                save_json_file(TODO_FILE, todos)
                log_ok("Tugas berhasil ditambahkan.")
                time.sleep(0.6)
        elif p == "t" and todos:
            num = input(f"{pal['accent']}Nomor tugas > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(todos):
                todos[int(num) - 1]["done"] = not todos[int(num) - 1].get("done", False)
                save_json_file(TODO_FILE, todos)
        elif p == "d" and todos:
            num = input(f"{pal['accent']}Nomor tugas yang dihapus > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(todos):
                todos.pop(int(num) - 1)
                save_json_file(TODO_FILE, todos)
        elif p == "0":
            return

def open_skills_menu(cfg: dict):
    while True:
        pal = get_palette(cfg.get("theme", "Cyan"))
        clear_screen()
        skills = list_skills(SKILLS_DIR)
        print(box_top(pal, "KEAHLIAN AI (REPOSITORI GITHUB)"))
        print(box_bottom(pal))
        print()

        if not skills:
            print(f"  {GRAY}Belum ada keahlian tambahan yang terpasang.{RESET}")
        else:
            for i, s in enumerate(skills, 1):
                st = f"{GREEN}[AKTIF]{RESET}" if s.get("enabled") else f"{YELLOW}[NONAKTIF]{RESET}"
                print(f"  {pal['accent']}[{i}]{RESET} {st} {WHITE}{s['name']}{RESET} {GRAY}({s.get('size', 0)} karakter){RESET}")

        print(f"""
  {pal['accent']}[a]{WHITE} Pasang dari URL Repositori GitHub
  {pal['accent']}[t]{WHITE} Aktifkan / Nonaktifkan
  {pal['accent']}[d]{WHITE} Hapus Keahlian
  {pal['accent']}[0]{WHITE} Kembali
""")
        pilih = input(f"{pal['bold']}Pilih > {WHITE}").strip().lower()
        sys.stdout.write(RESET)

        if pilih == "a":
            url = input(f"{pal['accent']}Tempel URL GitHub > {WHITE}").strip()
            sys.stdout.write(RESET)
            if url:
                custom = input(f"{GRAY}Nama khusus (kosongkan untuk otomatis) > {WHITE}").strip()
                sys.stdout.write(RESET)
                log_info(f"Mengunduh berkas keahlian dari {url}...")
                ok, msg = install_skill_from_url(SKILLS_DIR, url, custom)
                (log_ok if ok else log_error)(msg)
                time.sleep(1.2)
        elif pilih == "t" and skills:
            num = input(f"{pal['accent']}Nomor keahlian > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(skills):
                ok, msg = toggle_skill(SKILLS_DIR, skills[int(num) - 1]["name"])
                (log_ok if ok else log_error)(msg)
                time.sleep(0.9)
        elif pilih == "d" and skills:
            num = input(f"{pal['accent']}Nomor keahlian yang dihapus > {WHITE}").strip()
            sys.stdout.write(RESET)
            if num.isdigit() and 1 <= int(num) <= len(skills):
                ok, msg = remove_skill(SKILLS_DIR, skills[int(num) - 1]["name"])
                (log_ok if ok else log_error)(msg)
                time.sleep(0.9)
        elif pilih == "0":
            return

def open_settings_menu(cfg: dict) -> dict:
    while True:
        pal = get_palette(cfg.get("theme", "Cyan"))
        clear_screen()
        mode_labels = {
            "ask": "Tanya Dulu (Aman)",
            "auto": "Otomatis Langsung",
            "block": "Blokir Semua Perintah",
        }
        masked_key = cfg["api_key"][:6] + "••••••" + cfg["api_key"][-4:] if len(cfg["api_key"]) > 10 else "••••••"
        pin_status = "Aktif" if cfg.get("pin_hash") else "Nonaktif"

        print(box_top(pal, "PENGATURAN SISTEM"))
        print(box_row(pal, " Github : NanzStudio", pal["accent"]))
        print(box_bottom(pal))
        print()
        print(f"  {pal['accent']}[1]{WHITE} Nama Pengguna      : {cfg['user_name']}{RESET}")
        print(f"  {pal['accent']}[2]{WHITE} Profil Peran       : {cfg.get('user_role', 'Umum')}{RESET}")
        print(f"  {pal['accent']}[3]{WHITE} Warna Tema         : {cfg['theme']}{RESET}")
        print(f"  {pal['accent']}[4]{WHITE} Mode Perintah      : {mode_labels.get(cfg.get('shell_mode', 'ask'))}{RESET}")
        print(f"  {pal['accent']}[5]{WHITE} Rincian Log        : {'Lengkap' if cfg.get('detailed_log', True) else 'Ringkas'}{RESET}")
        print(f"  {pal['accent']}[6]{WHITE} Gaya Bahasa AI     : {cfg.get('ai_style', 'Formal & Teliti')}{RESET}")
        print(f"  {pal['accent']}[7]{WHITE} Model AI           : {cfg.get('ai_model', AVAILABLE_MODELS[0])}{RESET}")
        print(f"  {pal['accent']}[8]{WHITE} Cadangan Otomatis  : {'Aktif' if cfg.get('auto_backup', True) else 'Nonaktif'}{RESET}")
        print(f"  {pal['accent']}[9]{WHITE} Batas Waktu Proses : {cfg.get('shell_timeout', 120)} detik{RESET}")
        print(f"  {pal['accent']}[p]{WHITE} PIN Keamanan       : {pin_status}{RESET}")
        print(f"  {pal['accent']}[s]{WHITE} Keahlian AI ({len(list_skills(SKILLS_DIR))} terpasang){RESET}")
        print(f"  {GRAY}[k] Kunci API Gemini   : {masked_key}{RESET}")
        print(f"\n  {pal['accent']}[0]{WHITE} Kembali ke Layar Utama{RESET}\n")

        pilih = input(f"{pal['bold']}Pilih menu > {WHITE}").strip().lower()
        sys.stdout.write(RESET)

        if pilih == "1":
            nama_baru = input(f"{pal['accent']}Masukkan nama baru > {WHITE}").strip()
            sys.stdout.write(RESET)
            if nama_baru:
                lama = cfg["user_name"]
                cfg["user_name"] = nama_baru
                save_config(cfg)
                mem = load_memory(nama_baru, cfg.get("user_role", "Umum"))
                mem["core"] = [
                    f"Nama pengguna aktif adalah {nama_baru}." if lama in item else item
                    for item in mem["core"]
                ]
                save_memory(mem)
                log_ok(f"Nama pengguna diperbarui menjadi {nama_baru}.")
                time.sleep(0.8)
        elif pilih == "2":
            cur = cfg.get("user_role", USER_ROLES[0])
            idx = USER_ROLES.index(cur) if cur in USER_ROLES else 0
            cfg["user_role"] = USER_ROLES[(idx + 1) % len(USER_ROLES)]
            save_config(cfg)
        elif pilih == "3":
            cfg["theme"] = select_theme_menu(cfg.get("theme", "Cyan"))
            save_config(cfg)
        elif pilih == "4":
            order = ["ask", "auto", "block"]
            cur = cfg.get("shell_mode", "ask")
            cfg["shell_mode"] = order[(order.index(cur) + 1) % len(order)]
            save_config(cfg)
        elif pilih == "5":
            cfg["detailed_log"] = not cfg.get("detailed_log", True)
            save_config(cfg)
        elif pilih == "6":
            styles = list(AI_STYLES.keys())
            cur = cfg.get("ai_style", styles[0])
            cfg["ai_style"] = styles[(styles.index(cur) + 1) % len(styles)]
            save_config(cfg)
        elif pilih == "7":
            cur = cfg.get("ai_model", AVAILABLE_MODELS[0])
            idx = AVAILABLE_MODELS.index(cur) if cur in AVAILABLE_MODELS else 0
            cfg["ai_model"] = AVAILABLE_MODELS[(idx + 1) % len(AVAILABLE_MODELS)]
            save_config(cfg)
        elif pilih == "8":
            cfg["auto_backup"] = not cfg.get("auto_backup", True)
            save_config(cfg)
        elif pilih == "9":
            timeouts = [30, 60, 120, 300]
            cur = cfg.get("shell_timeout", 120)
            idx = timeouts.index(cur) if cur in timeouts else 2
            cfg["shell_timeout"] = timeouts[(idx + 1) % len(timeouts)]
            save_config(cfg)
        elif pilih == "p":
            new_pin = getpass.getpass(f"{pal['accent']}Masukkan PIN baru (kosongkan untuk menonaktifkan) > {RESET}").strip()
            cfg["pin_hash"] = _hash_pin(new_pin) if new_pin else ""
            save_config(cfg)
            log_ok("Pengaturan PIN keamanan telah diperbarui.")
            time.sleep(0.8)
        elif pilih == "s":
            open_skills_menu(cfg)
        elif pilih == "k":
            key_baru = input(f"{pal['accent']}Tempel Kunci API Gemini baru > {WHITE}").strip()
            sys.stdout.write(RESET)
            if len(key_baru) >= 10:
                cfg["api_key"] = key_baru
                save_config(cfg)
                log_ok("Kunci API berhasil diperbarui.")
                time.sleep(0.8)
            else:
                log_warn("Format kunci API tidak valid.")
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
                log_warn(f"Pembaruan tersedia: v{remote_ver} (versi terpasang v{LOCAL_VERSION})")
                if notes:
                    print(f"{GRAY}Catatan rilis: {notes}{RESET}")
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
            log_info("Menjalankan sinkronisasi: git pull --rebase")
            res = subprocess.run(["git", "-C", BASE_DIR, "pull", "--rebase"], text=True, capture_output=True, timeout=30)
            if res.returncode == 0:
                log_ok("Pembaruan berhasil diterapkan. Aplikasi akan dimulai ulang.")
                time.sleep(1.0)
                os.execv(sys.executable, [sys.executable] + sys.argv)
            else:
                log_error(f"Pembaruan melalui git gagal: {res.stderr.strip()}")
                return

        zip_url = f"https://github.com/{GITHUB_REPO}/archive/refs/heads/main.zip"
        log_info(f"Mengunduh arsip pembaruan dari {zip_url}...")
        resp = requests.get(zip_url, timeout=30)
        if resp.status_code != 200:
            log_error(f"Repositori belum dapat diakses (kode HTTP {resp.status_code}).")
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

        log_ok("Pembaruan berhasil dipasang. Aplikasi akan dimulai ulang.")
        time.sleep(1.0)
        os.execv(sys.executable, [sys.executable] + sys.argv)
    except Exception as e:
        log_error(f"Terjadi kendala saat pembaruan: {str(e)}")

def export_chat_history(user_name: str):
    mem = load_memory(user_name)
    out_file = os.path.join(DOWNLOAD_DIR, f"riwayat_obrolan_{int(time.time())}.txt")
    lines = []
    for msg in mem["chat"]:
        role = msg.get("role", "unknown").upper()
        for part in msg.get("parts", []):
            if "text" in part:
                lines.append(f"[{role}]\n{part['text']}\n")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    log_ok(f"Riwayat obrolan disimpan ke: {out_file}")

def show_full_menu(pal: dict):
    print()
    print(f"{pal['bold']}DAFTAR PERINTAH UTAMA{RESET}")
    print(f"{GRAY}{'─' * min(46, get_term_width() - 2)}{RESET}")
    cmds = [
        ("menu", "Menampilkan seluruh daftar perintah"),
        ("skills", "Mengelola & memasang keahlian AI dari GitHub"),
        ("catatan", "Mengelola catatan lokal pribadi"),
        ("todo", "Mengelola daftar tugas harian"),
        ("status", "Menampilkan spesifikasi sistem, RAM & suhu"),
        ("env", "Menampilkan direktori aktif & variabel sistem"),
        ("setting", "Mengubah seluruh pengaturan aplikasi & AI"),
        ("log", "Menampilkan 30 catatan proses terakhir"),
        ("log clear", "Membersihkan file catatan log"),
        ("export", "Mengekspor riwayat obrolan ke berkas .txt"),
        ("backup", "Menampilkan daftar titik cadangan otomatis"),
        ("undo", "Memulihkan berkas dari cadangan terakhir"),
        ("memori", "Menampilkan memori inti & jumlah pesan"),
        ("update", "Memeriksa & memasang pembaruan GitHub"),
        ("clear", "Membersihkan layar & menampilkan tajuk awal"),
        ("reset", "Mengosongkan riwayat obrolan"),
        ("exit", "Mengakhiri sesi dengan aman"),
    ]
    for k, v in cmds:
        print(f"  {pal['accent']}{k:<10}{RESET} : {WHITE}{v}{RESET}")
    print()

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
    user_role = cfg.get("user_role", "Umum")
    core_facts = "\n".join(f"- {item}" for item in mem["core"])
    style_desc = AI_STYLES.get(cfg.get("ai_style", "Formal & Teliti"), AI_STYLES["Formal & Teliti"])
    skills_block = get_active_skills_prompt(SKILLS_DIR)

    return {
        "parts": [{
            "text": (
                f"Anda adalah asisten terminal profesional versi {LOCAL_VERSION} yang dikembangkan oleh NanzStudio.\n"
                f"Pengguna yang sedang berinteraksi adalah {user_name} dengan peran {user_role}.\n\n"
                "STANDAR GAYA BAHASA:\n"
                f"- {style_desc}\n"
                "- DILARANG menyebut nama diri Anda sendiri (jangan menulis 'NEXUS', 'Saya NEXUS', atau kalimat perkenalan diri serupa).\n"
                "- Jika ditanya mengenai pembuat aplikasi, jawab bahwa pembuatnya adalah NanzStudio.\n"
                "- Jangan menggunakan format Markdown (*bold*, **bold**, _italic_, #). Gunakan teks polos yang rapi dengan spasi paragraf yang nyaman dibaca di layar terminal.\n\n"
                "KEBIJAKAN KEAMANAN & PENJALANAN PERINTAH:\n"
                "- JANGAN PERNAH memanggil tool pengubah sistem, `jalankan_perintah_shell`, `tulis_file`, `kontrol_hardware`, atau `update_sistem` apabila pengguna hanya bertanya, berdiskusi, atau belum memberikan instruksi secara tegas.\n"
                "- Jalankan tool tersebut HANYA apabila pengguna memberikan instruksi yang jelas dan spesifik.\n"
                "- Apabila permintaan berisiko atau kurang jelas, jelaskan langkah yang direncanakan terlebih dahulu dan minta konfirmasi pengguna.\n"
                "- Dilarang memodifikasi atau menghapus isi direktori utama (~ atau /sdcard) secara massal.\n\n"
                "DATA INTI PENGGUNA:\n"
                f"{core_facts}"
                f"{skills_block}"
            )
        }]
    }

def download_media(url: str, tipe: str = "video") -> str:
    log_info(f"Memulai pengunduhan media ({tipe}): {url}")
    ts = int(time.time())
    if tipe == "audio":
        out_tmpl = os.path.join(DOWNLOAD_DIR, f"media_audio_{ts}.%(ext)s")
        cmd = f'yt-dlp -x --audio-format mp3 -o "{out_tmpl}" "{url}"'
    else:
        out_tmpl = os.path.join(DOWNLOAD_DIR, f"media_video_{ts}.%(ext)s")
        cmd = f'yt-dlp -f "best[height<=720][ext=mp4]/best[ext=mp4]/best" -o "{out_tmpl}" "{url}"'

    try:
        res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=180)
        if res.returncode != 0:
            log_error(f"Pengunduhan gagal (kode keluar {res.returncode}).")
            return "Pengunduhan gagal. Pastikan tautan valid dan dapat diakses publik."
        kandidat = [os.path.join(DOWNLOAD_DIR, f) for f in os.listdir(DOWNLOAD_DIR) if str(ts) in f]
        if kandidat:
            log_ok(f"Berkas tersimpan di: {kandidat[0]}")
            return f"Media berhasil diunduh dan disimpan di: {kandidat[0]}"
        log_warn("Proses selesai namun berkas hasil tidak ditemukan.")
        return "Proses selesai namun berkas tidak ditemukan di direktori unduhan."
    except Exception as e:
        log_error(f"Kendala pengunduhan: {str(e)}")
        return f"Kendala pada layanan unduhan: {str(e)}"

def cari_gambar_pinterest(kata_kunci: str) -> str:
    log_info(f"Mencari referensi gambar: {kata_kunci}")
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
                    file_path = os.path.join(DOWNLOAD_DIR, f"gambar_{int(time.time())}.{ext}")
                    with open(file_path, "wb") as f:
                        f.write(img_data.content)
                    log_ok(f"Gambar tersimpan di: {file_path}")
                    return f"Gambar berhasil ditemukan dan disimpan di: {file_path}"
            except Exception:
                continue
        log_warn(f"Tidak ditemukan gambar yang sesuai untuk '{kata_kunci}'.")
        return f"Tidak ditemukan gambar yang sesuai untuk '{kata_kunci}'."
    except Exception as e:
        log_error(f"Kendala pencarian gambar: {str(e)}")
        return f"Kendala saat mencari gambar: {str(e)}"

def read_local_file(path_file: str, cfg: dict) -> str:
    target = os.path.expanduser(path_file)
    if cfg.get("detailed_log", True):
        log_info(f"Membaca berkas: {target}")
    if not os.path.exists(target):
        log_error(f"Berkas tidak ditemukan: {target}")
        return f"Berkas '{target}' tidak ditemukan."
    try:
        with open(target, "r", encoding="utf-8", errors="replace") as f:
            isi = f.read()
        if len(isi) > 12000:
            log_warn("Ukuran berkas cukup besar; bagian tengah dipersingkat.")
            isi = isi[:6000] + "\n...[bagian tengah dipotong]...\n" + isi[-6000:]
        return f"Isi berkas {target}:\n{isi}" if isi else f"Berkas {target} kosong."
    except Exception as e:
        log_error(f"Gagal membaca berkas: {str(e)}")
        return f"Gagal membaca berkas: {str(e)}"

def write_local_file(path_file: str, konten: str, cfg: dict, pal=None) -> str:
    target = os.path.expanduser(path_file)
    detailed = cfg.get("detailed_log", True)
    shell_mode = cfg.get("shell_mode", "ask")

    if detailed:
        log_info(f"Permintaan penulisan berkas: {target} ({len(konten)} karakter)")

    if shell_mode == "block":
        log_warn("Penulisan berkas dibatasi oleh pengaturan Mode Perintah.")
        return "Penulisan berkas diblokir sesuai pengaturan pengguna."

    if shell_mode == "ask":
        log_warn(f"Menunggu persetujuan penulisan berkas: {target}")
        izin = input(f"{pal['accent']}Izinkan penyimpanan ke berkas ini? (y/n): {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if izin != "y":
            log_warn("Penulisan berkas dibatalkan oleh pengguna.")
            return "Penulisan berkas dibatalkan oleh pengguna."
    try:
        snap = ""
        if cfg.get("auto_backup", True) and os.path.exists(target):
            snap = create_snapshot(target, f"tulis_file ({target})", BACKUP_DIR)
            if snap and detailed:
                log_info(f"Cadangan otomatis dibuat: {snap}")
        folder = os.path.dirname(target)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(target, "w", encoding="utf-8") as f:
            f.write(konten)
        log_ok(f"Berkas berhasil disimpan: {target}")
        info_snap = f" [Cadangan: {snap}]" if snap else ""
        return f"Berkas berhasil disimpan ke {target}.{info_snap}"
    except Exception as e:
        log_error(f"Gagal menulis berkas: {str(e)}")
        return f"Gagal menulis berkas: {str(e)}"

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
            append_cmd_log("DITOLAK", perintah, "pola berbahaya")
            return "Perintah ditolak otomatis demi keselamatan sistem."

    if shell_mode == "block":
        log_warn("Penjalanan perintah terminal dinonaktifkan pada pengaturan.")
        append_cmd_log("DITOLAK", perintah, "mode=block")
        return "Penjalanan perintah terminal sedang dinonaktifkan di pengaturan."

    print()
    print(f"{pal['accent']}PROSES PERINTAH TERMINAL{RESET}")
    print(f"{WHITE}$ {perintah}{RESET}")
    if detailed:
        log_info(f"Direktori: {os.getcwd()} | Batas waktu: {timeout_sec}d | Mode: {shell_mode}")

    if shell_mode == "ask":
        log_warn("Menunggu konfirmasi pengguna sebelum memproses perintah...")
        izin = input(f"{pal['accent']}Lanjutkan penjalanan perintah ini? (y/n): {WHITE}").strip().lower()
        sys.stdout.write(RESET)
        if izin != "y":
            log_warn("Perintah dibatalkan oleh pengguna.")
            append_cmd_log("BATAL", perintah)
            return "Perintah dibatalkan oleh pengguna."

    cwd = os.getcwd()
    home_dir = os.path.abspath(os.path.expanduser("~"))
    if cfg.get("auto_backup", True) and cwd != home_dir and any(k in perintah for k in ("mv ", "rm ", "cp ", ">", "sed ", "chmod ")):
        snap = create_snapshot(cwd, f"shell ({perintah[:40]})", BACKUP_DIR)
        if snap and detailed:
            log_info(f"Titik cadangan otomatis dibuat: {snap}")

    start_t = time.time()
    if detailed:
        log_info("Sedang memproses perintah...")

    try:
        res = subprocess.run(perintah, shell=True, text=True, capture_output=True, timeout=timeout_sec)
        elapsed = time.time() - start_t
        stdout_txt = res.stdout.strip()
        stderr_txt = res.stderr.strip()

        if stdout_txt:
            if detailed:
                log_info("Keluaran standar:")
            print(f"{GRAY}{stdout_txt}{RESET}")
        if stderr_txt:
            if res.returncode != 0:
                log_error("Rincian kegagalan (stderr):")
                print(f"{RED}{stderr_txt}{RESET}")
            else:
                log_warn("Catatan sistem (stderr):")
                print(f"{YELLOW}{stderr_txt}{RESET}")

        if res.returncode == 0:
            log_ok(f"Selesai (kode keluar: 0 | durasi: {elapsed:.2f} detik)")
            append_cmd_log("SELESAI", perintah, f"kode=0 durasi={elapsed:.2f}d")
        else:
            log_error(f"Gagal (kode keluar: {res.returncode} | durasi: {elapsed:.2f} detik)")
            append_cmd_log("GALAT", perintah, f"kode={res.returncode} durasi={elapsed:.2f}d")
        print()

        out = (stdout_txt + ("\n" + stderr_txt if stderr_txt else "")).strip()
        if len(out) > 8000:
            out = out[:4000] + "\n...[dipotong]...\n" + out[-4000:]
        return f"Kode keluar: {res.returncode}\nKeluaran:\n{out}" if out else f"Selesai (kode keluar: {res.returncode})."
    except subprocess.TimeoutExpired:
        log_error(f"Proses dihentikan karena melampaui batas waktu {timeout_sec} detik.")
        append_cmd_log("TIMEOUT", perintah, f">{timeout_sec}d")
        return f"Proses dihentikan karena melampaui batas waktu {timeout_sec} detik."
    except Exception as e:
        log_error(f"Kendala sistem: {str(e)}")
        append_cmd_log("GALAT", perintah, str(e))
        return f"Kendala saat memproses perintah: {str(e)}"

TOOLS = [{
    "functionDeclarations": [
        {
            "name": "update_sistem",
            "description": "Memeriksa dan memasang pembaruan aplikasi dari GitHub. Panggil hanya jika pengguna meminta pembaruan secara tegas.",
            "parameters": {"type": "OBJECT", "properties": {}}
        },
        {
            "name": "kontrol_hardware",
            "description": "Mengendalikan fitur perangkat keras dan sensor. Panggil hanya jika pengguna meminta secara tegas.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "aksi": {"type": "STRING", "description": "Nama aksi perangkat keras"},
                    "parameter": {"type": "STRING", "description": "Parameter utama opsional"},
                    "parameter2": {"type": "STRING", "description": "Parameter kedua opsional"}
                },
                "required": ["aksi"]
            }
        },
        {
            "name": "kelola_software",
            "description": "Mengelola informasi sistem, aplikasi, berkas, pemulihan cadangan, arsip ZIP, jaringan, dan utilitas.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "aksi": {"type": "STRING", "description": "Nama aksi perangkat lunak"},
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
                    "url": {"type": "STRING", "description": "Alamat URL media"},
                    "tipe": {"type": "STRING", "description": "'video' atau 'audio'"}
                },
                "required": ["url"]
            }
        },
        {
            "name": "cari_gambar_pinterest",
            "description": "Mencari dan mengunduh referensi gambar.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "kata_kunci": {"type": "STRING", "description": "Kata kunci pencarian"}
                },
                "required": ["kata_kunci"]
            }
        },
        {
            "name": "jalankan_perintah_shell",
            "description": "Menjalankan perintah terminal. Dilarang dipanggil kecuali pengguna memberikan instruksi tegas.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "perintah": {"type": "STRING", "description": "Perintah terminal non-interaktif"}
                },
                "required": ["perintah"]
            }
        },
        {
            "name": "baca_file",
            "description": "Membaca isi berkas lokal.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path_file": {"type": "STRING", "description": "Lokasi berkas"}
                },
                "required": ["path_file"]
            }
        },
        {
            "name": "tulis_file",
            "description": "Menulis atau memperbarui berkas lokal.",
            "parameters": {
                "type": "OBJECT",
                "properties": {
                    "path_file": {"type": "STRING", "description": "Lokasi berkas tujuan"},
                    "konten": {"type": "STRING", "description": "Isi berkas"}
                },
                "required": ["path_file", "konten"]
            }
        },
        {
            "name": "simpan_memori_inti",
            "description": "Menyimpan fakta penting mengenai pengguna ke memori inti.",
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

def send_ai_request(contents: list, cfg: dict, mem: dict):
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
            log_info(f"Menghubungi layanan AI ({model_name})...")
        try:
            res = requests.post(url, json=payload, timeout=90)
            if res.status_code == 200:
                return res.json()
            if res.status_code in (400, 401, 403):
                raise RuntimeError("Kunci API tidak valid atau ditolak. Silakan periksa kembali pada menu 'setting'.")
            if res.status_code in (429, 500, 502, 503, 504):
                if idx < len(attempts) - 1:
                    log_warn(f"Layanan AI sedang padat (HTTP {res.status_code}), mencoba jalur cadangan...")
                    time.sleep(delay)
                    continue
                raise RuntimeError("Layanan AI sedang mengalami antrean tinggi. Silakan coba kembali beberapa saat lagi.")
            raise RuntimeError(f"Gangguan layanan AI (kode {res.status_code}).")
        except requests.exceptions.ConnectionError:
            if idx < len(attempts) - 1:
                log_warn("Koneksi terputus, mencoba kembali...")
                time.sleep(delay)
                continue
            raise RuntimeError("Koneksi internet terputus atau tidak stabil.")
        except requests.exceptions.Timeout:
            if idx < len(attempts) - 1:
                log_warn("Waktu tunggu koneksi habis, mencoba kembali...")
                time.sleep(delay)
                continue
            raise RuntimeError("Waktu koneksi ke server AI melampaui batas.")

def process_chat_turn(prompt_text: str, cfg: dict, pal: dict) -> str:
    user_name = cfg["user_name"]
    user_role = cfg.get("user_role", "Umum")
    mem = load_memory(user_name, user_role)

    mem["chat"].append({"role": "user", "parts": [{"text": prompt_text}]})
    save_memory(mem)

    executed_signatures = set()

    while True:
        context_slice = prepare_api_context(mem["chat"])
        data = send_ai_request(context_slice, cfg, mem)

        candidates = data.get("candidates", [])
        if not candidates:
            return "Tidak menerima respons yang valid dari layanan AI."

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
                    out = "Proses pembaruan sistem telah selesai dijalankan."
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
                    out = download_media(args.get("url", ""), args.get("tipe", "video"))
                elif fn_name == "cari_gambar_pinterest":
                    out = cari_gambar_pinterest(args.get("kata_kunci", ""))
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
                        log_info(f"Memori inti diperbarui: {fakta}")
                        out = f"Informasi '{fakta}' telah disimpan ke memori inti."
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
                log_warn("Pengulangan perintah otomatis terdeteksi dan dihentikan.")
                return "Proses dihentikan otomatis untuk mencegah pengulangan berlebih."

            mem["chat"].append({"role": "user", "parts": func_responses})
            save_memory(mem)
        else:
            raw_text = "".join(p.get("text", "") for p in parts)
            return clean_ai_text(raw_text)

def main():
    cfg = load_config()
    if not cfg or not cfg.get("api_key"):
        cfg = run_first_time_setup()
    else:
        if not verify_login_pin(cfg):
            log_error("Akses ditolak. Program dihentikan.")
            return

    env_os, _ = detect_environment()

    def refresh_home():
        pal = get_palette(cfg.get("theme", "Cyan"))
        snaps = list_snapshots(BACKUP_DIR)
        skills = list_skills(SKILLS_DIR)
        print_main_banner(
            version=LOCAL_VERSION,
            os_label=env_os,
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

            if cmd == "catatan":
                open_notes_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "todo":
                open_todo_menu(cfg)
                pal = refresh_home()
                continue

            if cmd == "export":
                export_chat_history(user_name)
                continue

            if cmd == "env":
                print()
                print(f"{pal['bold']}INFORMASI LINGKUNGAN KERJA{RESET}")
                print(f"  {WHITE}Direktori Aplikasi : {BASE_DIR}{RESET}")
                print(f"  {WHITE}Direktori Data     : {DATA_DIR}{RESET}")
                print(f"  {WHITE}Direktori Unduhan  : {DOWNLOAD_DIR}{RESET}")
                print(f"  {WHITE}Direktori Saat Ini : {os.getcwd()}{RESET}")
                print(f"  {WHITE}Shell Aktif        : {os.environ.get('SHELL', 'Tidak diketahui')}{RESET}\n")
                continue

            if cmd == "log clear":
                if os.path.exists(CMD_LOG_FILE):
                    os.remove(CMD_LOG_FILE)
                log_ok("Seluruh catatan log telah dibersihkan.")
                continue

            if cmd == "log":
                print()
                if not os.path.exists(CMD_LOG_FILE):
                    log_info("Belum ada catatan log perintah.")
                else:
                    with open(CMD_LOG_FILE, "r", encoding="utf-8", errors="replace") as f:
                        lines = f.readlines()[-30:]
                    print(f"{pal['bold']}RIWAYAT CATATAN LOG (30 TERAKHIR){RESET}")
                    for ln in lines:
                        ln = ln.rstrip("\n")
                        if "[GALAT]" in ln or "[TIMEOUT]" in ln or "[DITOLAK]" in ln:
                            print(f"{RED}{ln}{RESET}")
                        elif "[PERINGATAN]" in ln or "[BATAL]" in ln:
                            print(f"{YELLOW}{ln}{RESET}")
                        elif "[SELESAI]" in ln:
                            print(f"{GREEN}{ln}{RESET}")
                        else:
                            print(f"{GRAY}{ln}{RESET}")
                print()
                continue

            if cmd == "backup":
                snaps = list_snapshots(BACKUP_DIR)
                print()
                if not snaps:
                    log_info("Belum ada titik cadangan otomatis.")
                else:
                    print(f"{pal['bold']}DAFTAR CADANGAN OTOMATIS ({len(snaps)}){RESET}")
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
                mem = load_memory(user_name, cfg.get("user_role", "Umum"))
                print()
                print(f"{pal['bold']}MEMORI INTI PENGGUNA{RESET}")
                for i, item in enumerate(mem["core"], 1):
                    print(f"  {pal['accent']}[{i}]{RESET} {WHITE}{item}{RESET}")
                print(f"  {GRAY}Total Pesan Tersimpan: {len(mem['chat'])}{RESET}\n")
                continue

            if cmd == "update":
                perform_update(pal)
                continue

            if cmd == "reset":
                mem = load_memory(user_name, cfg.get("user_role", "Umum"))
                log_warn(f"Tindakan ini akan menghapus {len(mem['chat'])} pesan riwayat obrolan. Memori inti dan pengaturan tetap tersimpan.")
                konf = input(f"{pal['accent']}Ketik 'RESET' untuk konfirmasi atau tekan Enter untuk batal > {WHITE}").strip()
                sys.stdout.write(RESET)
                if konf == "RESET":
                    mem["chat"] = []
                    save_memory(mem)
                    log_ok("Riwayat obrolan berhasil dikosongkan.")
                else:
                    log_info("Penghapusan riwayat dibatalkan.")
                print()
                continue

            jawaban = process_chat_turn(trimmed, cfg, pal)
            wrapped = wrap_text_for_term(jawaban, indent="")
            print(f"\n{pal['bold']}Tanggapan:{RESET}\n{WHITE}{wrapped}{RESET}\n")

        except KeyboardInterrupt:
            log_warn("Sesi dihentikan oleh pengguna.")
            break
        except RuntimeError as err_msg:
            log_error(str(err_msg))
            print()
        except Exception as e:
            log_error(f"Terjadi gangguan sistem: {str(e)}")
            print()

if __name__ == "__main__":
    main()
