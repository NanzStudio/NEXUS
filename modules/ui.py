import os
import re
import sys
import time

THEMES = {
    "Cyan": {"bold": "\033[1;36m", "normal": "\033[96m"},
    "Hijau Neon": {"bold": "\033[1;32m", "normal": "\033[92m"},
    "Biru Elektrik": {"bold": "\033[1;34m", "normal": "\033[94m"},
    "Ungu": {"bold": "\033[1;35m", "normal": "\033[95m"},
    "Merah": {"bold": "\033[1;31m", "normal": "\033[91m"},
    "Kuning Emas": {"bold": "\033[1;33m", "normal": "\033[93m"},
    "Putih Monokrom": {"bold": "\033[1;37m", "normal": "\033[97m"}
}

WHITE = "\033[97m"
GRAY = "\033[90m"
RESET = "\033[0m"

def get_palette(theme_name="Cyan"):
    t = THEMES.get(theme_name, THEMES["Cyan"])
    return {
        "bold": t["bold"],
        "accent": t["normal"],
        "white": WHITE,
        "gray": GRAY,
        "reset": RESET
    }

def clear_screen():
    sys.stdout.write("\033[2J\033[3J\033[H")
    sys.stdout.flush()
    os.system("cls" if os.name == "nt" else "clear")

def clean_ai_text(text: str) -> str:
    if not text:
        return ""
    # Hapus format bold, italic, strikethrough, dan heading markdown agar bersih di terminal
    cleaned = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    cleaned = re.sub(r"__(.*?)__", r"\1", cleaned)
    cleaned = re.sub(r"(?<!\*)\*(?!\*)(.*?)(?<!\*)\*(?!\*)", r"\1", cleaned)
    cleaned = re.sub(r"(?<!_)_(?!_)(.*?)(?<!_)_(?!_)", r"\1", cleaned)
    cleaned = re.sub(r"~~(.*?)~~", r"\1", cleaned)
    cleaned = re.sub(r"^#{1,6}\s+", "", cleaned, flags=re.MULTILINE)
    cleaned = cleaned.replace("`", "")
    return cleaned.strip()

def _read_key():
    if os.name == "nt":
        import msvcrt
        ch = msvcrt.getch()
        if ch in (b"\x00", b"\xe0"):
            ch2 = msvcrt.getch()
            if ch2 == b"H":
                return "UP"
            if ch2 == b"P":
                return "DOWN"
        if ch in (b"\r", b"\n"):
            return "ENTER"
        return ""
    else:
        import tty
        import termios
        fd = sys.stdin.fileno()
        old = termios.tcgetattr(fd)
        try:
            tty.setraw(fd)
            ch = sys.stdin.read(1)
            if ch == "\x1b":
                ch2 = sys.stdin.read(1)
                if ch2 == "[":
                    ch3 = sys.stdin.read(1)
                    if ch3 == "A":
                        return "UP"
                    if ch3 == "B":
                        return "DOWN"
            elif ch in ("\r", "\n"):
                return "ENTER"
            elif ch == "\x03":
                raise KeyboardInterrupt
            return ""
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old)

def select_theme_menu(current_theme="Cyan") -> str:
    names = list(THEMES.keys())
    idx = names.index(current_theme) if current_theme in names else 0

    while True:
        clear_screen()
        pal = get_palette(names[idx])
        print(f"{pal['bold']}┌─ PILIH WARNA AKSEN ANTARMUKA ──────────────┐{RESET}")
        print(f"{pal['bold']}│{WHITE} Gunakan Panah Atas/Bawah lalu tekan Enter {pal['bold']}│{RESET}")
        print(f"{pal['bold']}└────────────────────────────────────────────┘{RESET}\n")

        for i, name in enumerate(names):
            t_col = THEMES[name]["bold"]
            if i == idx:
                print(f"  {t_col}> [●] {name}{RESET}")
            else:
                print(f"  {GRAY}  [ ] {name}{RESET}")

        print(f"\n{GRAY}Pratinjau warna aktif: {pal['bold']}NEXUS > Halo, siap membantu!{RESET}")
        key = _read_key()
        if key == "UP":
            idx = (idx - 1) % len(names)
        elif key == "DOWN":
            idx = (idx + 1) % len(names)
        elif key == "ENTER":
            return names[idx]

def show_welcome_animation(user_name: str, theme_name: str):
    pal = get_palette(theme_name)
    clear_screen()
    steps = [
        "Memverifikasi kunci akses AI...",
        "Memuat modul hardware & software lintas platform...",
        "Menyiapkan ruang memori lokal aman...",
        "Sinkronisasi antarmuka selesai."
    ]
    print(f"{pal['bold']}[ INISIALISASI SISTEM NEXUS ]{RESET}\n")
    for s in steps:
        print(f"  {pal['accent']}[*]{WHITE} {s}{RESET}")
        time.sleep(0.35)
    time.sleep(0.4)

    clear_screen()
    print(f"""{pal['bold']}
 ███████╗███████╗██╗      █████╗ ███╗   ███╗ █████╗ ████████╗
 ██╔════╝██╔════╝██║     ██╔══██╗████╗ ████║██╔══██╗╚══██╔══╝
 ███████╗█████╗  ██║     ███████║██╔████╔██║███████║   ██║   
 ╚════██║██╔══╝  ██║     ██╔══██║██║╚██╔╝██║██╔══██║   ██║   
 ███████║███████╗███████╗██║  ██║██║ ╚═╝ ██║██║  ██║   ██║   
 ╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝   
  ██████╗  █████╗ ████████╗ █████╗ ███╗   ██╗ ██████╗ ██╗
  ██╔══██╗██╔══██╗╚══██╔══╝██╔══██╗████╗  ██║██╔════╝ ██║
  ██║  ██║███████║   ██║   ███████║██╔██╗ ██║██║  ███╗██║
  ██║  ██║██╔══██║   ██║   ██╔══██║██║╚██╗██║██║   ██║╚═╝
  ██████╔╝██║  ██║   ██║   ██║  ██║██║ ╚████║╚██████╔╝██╗
  ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ ╚═╝
{RESET}
  {pal['accent']}Halo, {WHITE}{user_name}{pal['accent']}! Lingkungan kerja NEXUS v1.0 siap digunakan.{RESET}
""")
    time.sleep(1.5)

def print_main_banner(version: str, os_label: str, ram_str: str, core_count: int, chat_count: int, theme_name: str):
    clear_screen()
    pal = get_palette(theme_name)

    # Total lebar bagian dalam tepat 44 karakter (17 kiri + 1 pemisah + 26 kanan)
    kiri_1 = f" NEXUS v{version}".ljust(17)
    kanan_1 = " Github : NanzStudio".ljust(26)
    kiri_2 = f" {os_label[:15]}".ljust(17)
    kanan_2 = f" Data: {core_count} Inti / {chat_count} Log".ljust(26)

    print(f"""{pal['bold']}
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝{RESET}
{pal['bold']}┌────────────────────────────────────────────┐{RESET}
{pal['bold']}│{WHITE}{kiri_1}{GRAY}│{pal['accent']}{kanan_1}{pal['bold']}│{RESET}
{pal['bold']}│{WHITE}{kiri_2}{GRAY}│{pal['accent']}{kanan_2}{pal['bold']}│{RESET}
{pal['bold']}└────────────────────────────────────────────┘{RESET}
{GRAY} Perintah: menu | status | setting | clear | exit{RESET}
""")
