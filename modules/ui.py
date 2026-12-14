import os
import re
import sys
import time
import shutil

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
SOFT_WHITE = "\033[37m"
GRAY = "\033[90m"
RESET = "\033[0m"

def get_box_width() -> int:
    cols = shutil.get_terminal_size((48, 24)).columns
    return max(32, min(48, cols - 2))

def get_palette(theme_name="Cyan"):
    t = THEMES.get(theme_name, THEMES["Cyan"])
    return {
        "bold": t["bold"],
        "accent": t["normal"],
        "white": WHITE,
        "soft": SOFT_WHITE,
        "gray": GRAY,
        "reset": RESET
    }

def clear_screen():
    sys.stdout.write("\033[2J\033[3J\033[H")
    sys.stdout.flush()
    os.system("cls" if os.name == "nt" else "clear")

def box_top(pal: dict, title: str = "") -> str:
    w = get_box_width()
    if title:
        label = f"─ {title[:w-4]} "
        fill = "─" * max(0, w - len(label))
        return f"{pal['bold']}┌{label}{fill}┐{RESET}"
    return f"{pal['bold']}┌{'─' * w}┐{RESET}"

def box_bottom(pal: dict) -> str:
    w = get_box_width()
    return f"{pal['bold']}└{'─' * w}┘{RESET}"

def box_row(pal: dict, text: str, text_color: str = WHITE) -> str:
    w = get_box_width()
    clean_txt = text[:w].ljust(w)
    return f"{pal['bold']}│{text_color}{clean_txt}{pal['bold']}│{RESET}"

def box_split_row(pal: dict, left_text: str, right_text: str, left_col: str = WHITE, right_col: str = None) -> str:
    if right_col is None:
        right_col = pal["accent"]
    w = get_box_width()
    left_w = min(16, w // 2 - 1)
    right_w = w - left_w - 1
    l_str = left_text[:left_w].ljust(left_w)
    r_str = right_text[:right_w].ljust(right_w)
    return f"{pal['bold']}│{left_col}{l_str}{pal['gray']}│{right_col}{r_str}{pal['bold']}│{RESET}"

def render_nexus_logo(pal: dict):
    cols = shutil.get_terminal_size((48, 24)).columns
    if cols >= 46:
        print(f"""{pal['bold']}
 ███╗   ██╗███████╗██╗  ██╗██╗   ██╗███████╗
 ████╗  ██║██╔════╝╚██╗██╔╝██║   ██║██╔════╝
 ██╔██╗ ██║█████╗   ╚███╔╝ ██║   ██║███████╗
 ██║╚██╗██║██╔══╝   ██╔██╗ ██║   ██║╚════██║
 ██║ ╚████║███████╗██╔╝ ██╗╚██████╔╝███████║
 ╚═╝  ╚═══╝╚══════╝╚═╝  ╚═╝ ╚═════╝ ╚══════╝{RESET}""")
    elif cols >= 30:
        print(f"""{pal['bold']}
 █▄ █ █▀▀ ▀▄▀ █ █ █▀
 █ ▀█ ██▄ █ █ █▄█ ▄█{RESET}""")
    else:
        print(f"\n{pal['bold']} [ N E X U S ]{RESET}")

def clean_ai_text(text: str) -> str:
    if not text:
        return ""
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
        print(box_top(pal, "PILIH WARNA AKSEN"))
        print(box_row(pal, " Panah Atas/Bawah + Enter", WHITE))
        print(box_bottom(pal))
        print()

        for i, name in enumerate(names):
            t_col = THEMES[name]["bold"]
            if i == idx:
                print(f"  {t_col}> [●] {name}{RESET}")
            else:
                print(f"  {SOFT_WHITE}  [ ] {name}{RESET}")

        print(f"\n{WHITE}Pratinjau: {pal['bold']}NEXUS > Siap membantu.{RESET}")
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
        "Mengaktifkan sistem Auto-Backup...",
        "Memuat modul hardware & software...",
        "Sinkronisasi antarmuka selesai."
    ]
    print(f"{pal['bold']}[ INISIALISASI SISTEM ]{RESET}\n")
    for s in steps:
        print(f"  {pal['accent']}[*]{WHITE} {s}{RESET}")
        time.sleep(0.35)
    time.sleep(0.4)

    clear_screen()
    cols = shutil.get_terminal_size((48, 24)).columns
    if cols >= 62:
        print(f"""{pal['bold']}
 ███████╗███████╗██╗      █████╗ ███╗   ███╗ █████╗ ████████╗
 ██╔════╝██╔════╝██║     ██╔══██╗████╗ ████║██╔══██╗╚══██╔══╝
 ███████╗█████╗  ██║     ███████║██╔████╔██║███████║   ██║   
 ╚════██║██╔══╝  ██║     ██╔══██║██║╚██╔╝██║██╔══██║   ██║   
 ███████║███████╗███████╗██║  ██║██║ ╚═╝ ██║██║  ██║   ██║   
 ╚══════╝╚══════╝╚══════╝╚═╝  ╚═╝╚═╝     ╚═╝╚═╝  ╚═╝   ╚═╝   
  ██████╗  █████╗ ████████╗ █████╗ ███╗   ██╗ ██████╗ 
  ██╔══██╗██╔══██╗╚══██╔══╝██╔══██╗████╗  ██║██╔════╝ 
  ██║  ██║███████║   ██║   ███████║██╔██╗ ██║██║  ███╗
  ██║  ██║██╔══██║   ██║   ██╔══██║██║╚██╗██║██║   ██║
  ██████╔╝██║  ██║   ██║   ██║  ██║██║ ╚████║╚██████╔╝
  ╚═════╝ ╚═╝  ╚═╝   ╚═╝   ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝ 
{RESET}""")
    else:
        render_nexus_logo(pal)
        print(f"\n  {pal['bold']}SELAMAT DATANG{RESET}")

    print(f"\n  {pal['accent']}Halo, {WHITE}{user_name}{pal['accent']}. Lingkungan kerja siap digunakan.{RESET}\n")
    time.sleep(1.5)

def print_main_banner(version: str, os_label: str, core_count: int, chat_count: int, backup_count: int, theme_name: str):
    clear_screen()
    pal = get_palette(theme_name)

    render_nexus_logo(pal)
    print(box_top(pal))
    print(box_split_row(pal, f" NEXUS v{version}", " Github : NanzStudio", WHITE, pal["accent"]))
    print(box_split_row(pal, f" {os_label}", f" {core_count} Inti | {backup_count} Backup", WHITE, pal["accent"]))
    print(box_bottom(pal))
    print(f"{SOFT_WHITE} menu | status | setting | undo | clear | exit{RESET}\n")
