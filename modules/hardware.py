import os
import json
import time
import shutil
import platform
import subprocess

ROOT_REQUIRED_MSG = (
    "Fitur ini memerlukan hak akses root (superuser), sedangkan perangkatmu saat ini "
    "berjalan dalam mode non-root sehingga fitur tersebut tidak tersedia."
)

def detect_environment():
    sys_name = platform.system()
    prefix = os.environ.get("PREFIX", "")
    if "com.termux" in prefix or os.path.exists("/data/data/com.termux"):
        env_os = "Termux (Android)"
    elif sys_name == "Linux":
        env_os = "Linux"
    elif sys_name == "Darwin":
        env_os = "macOS"
    else:
        env_os = sys_name or "Unknown"

    is_root = False
    try:
        if hasattr(os, "geteuid") and os.geteuid() == 0:
            is_root = True
    except Exception:
        pass

    return env_os, is_root

def execute_hardware_action(aksi: str, param1: str = "", param2: str = "", download_dir: str = ".") -> str:
    aksi = aksi.strip().lower()
    p1 = param1.strip()
    p2 = param2.strip()
    env_os, is_root = detect_environment()

    # Kategori fitur khusus Root (dipisahkan dari mode normal)
    root_only_actions = {
        "reboot_perangkat",
        "shutdown_perangkat",
        "drop_cache_kernel",
        "airplane_mode_root"
    }
    if aksi in root_only_actions:
        if not is_root:
            return ROOT_REQUIRED_MSG
        root_cmds = {
            "reboot_perangkat": "reboot",
            "shutdown_perangkat": "reboot -p",
            "drop_cache_kernel": "sync && echo 3 > /proc/sys/vm/drop_caches",
            "airplane_mode_root": f"settings put global airplane_mode_on {'1' if p1 == 'on' else '0'}"
        }
        res = subprocess.run(root_cmds[aksi], shell=True, text=True, capture_output=True, timeout=15)
        return (res.stdout + res.stderr).strip() or f"Perintah root '{aksi}' berhasil dijalankan."

    # Fitur Non-Root Lintas Platform
    try:
        if env_os == "Termux (Android)":
            if not shutil.which("termux-battery-status") and aksi not in ["info_perangkat", "suhu_cpu", "buka_musik_app", "sms_kirim"]:
                return "Paket 'termux-api' belum terpasang atau aplikasi pendamping Termux:API belum diinstal."

            ts = int(time.time())
            foto_path = os.path.join(download_dir, f"cam_{ts}.jpg")
            cmd_map = {
                "senter_on": "termux-torch on",
                "senter_off": "termux-torch off",
                "kecerahan": f"termux-brightness {p1 if p1.isdigit() else '128'}",
                "kecerahan_auto": "termux-brightness auto",
                "volume_musik": f"termux-volume music {p1 if p1.isdigit() else '8'}",
                "volume_ring": f"termux-volume ring {p1 if p1.isdigit() else '5'}",
                "volume_alarm": f"termux-volume alarm {p1 if p1.isdigit() else '5'}",
                "volume_notif": f"termux-volume notification {p1 if p1.isdigit() else '5'}",
                "getar": f"termux-vibrate -d {p1 if p1.isdigit() else '500'}",
                "tts_bicara": f"termux-tts-speak {json.dumps(p1 if p1 else 'Halo')}",
                "baterai": "termux-battery-status",
                "suhu_cpu": "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo N/A",
                "info_perangkat": "getprop ro.product.model && getprop ro.build.version.release && uname -m",
                "wifi_info": "termux-wifi-connectioninfo",
                "wifi_scan": "termux-wifi-scaninfo",
                "wifi_on": "termux-wifi-enable true",
                "wifi_off": "termux-wifi-enable false",
                "kontak_cari": "termux-contact-list",
                "telepon": f"termux-telephony-call {p1}",
                "sms_kirim": f'am start -a android.intent.action.SENDTO -d "smsto:{p1}" --es sms_body {json.dumps(p2)}',
                "notif_baca": "termux-notification-list",
                "notif_kirim": f'termux-notification --id nexus_note --title {json.dumps(p1 if p1 else "NEXUS")} --content {json.dumps(p2 if p2 else p1)}',
                "clipboard_baca": "termux-clipboard-get",
                "clipboard_tulis": f"termux-clipboard-set {json.dumps(p1)}",
                "musik_play": f"termux-media-player play {json.dumps(p1)}" if p1 else "termux-media-player play",
                "musik_pause": "termux-media-player pause",
                "musik_stop": "termux-media-player stop",
                "buka_musik_app": "am start -a android.intent.action.MUSIC_PLAYER",
                "foto_kamera": f"termux-camera-photo -c {p1 if p1 in ['0','1'] else '0'} {foto_path}",
                "lokasi_gps": "termux-location -p network"
            }

            cmd = cmd_map.get(aksi)
            if not cmd:
                return f"Aksi hardware '{aksi}' tidak tersedia atau tidak dikenali."

            res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=25)
            out = (res.stdout + res.stderr).strip()

            if aksi == "suhu_cpu" and out.isdigit():
                val = int(out)
                return f"Suhu sensor utama: {(val / 1000.0 if val > 1000 else val):.1f}°C"
            if aksi == "foto_kamera" and os.path.exists(foto_path):
                return f"Foto berhasil disimpan di: {foto_path}"
            if aksi == "kontak_cari" and p1 and out:
                try:
                    daftar = json.loads(out)
                    cocok = [c for c in daftar if p1.lower() in c.get("name", "").lower()]
                    return json.dumps(cocok[:15], ensure_ascii=False) if cocok else f"Kontak '{p1}' tidak ditemukan."
                except Exception:
                    pass
            return out[:6000] if out else f"Aksi '{aksi}' berhasil dijalankan."

        elif env_os == "Linux":
            linux_map = {
                "baterai": "upower -i $(upower -e | grep BAT | head -n 1) 2>/dev/null || acpi -b 2>/dev/null || echo 'Info baterai tidak tersedia'",
                "suhu_cpu": "cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || sensors 2>/dev/null || echo N/A",
                "info_perangkat": "uname -a && lscpu | head -n 10",
                "notif_kirim": f"notify-send {json.dumps(p1 if p1 else 'NEXUS')} {json.dumps(p2 if p2 else p1)}",
                "clipboard_baca": "xclip -o -selection clipboard 2>/dev/null || wl-paste 2>/dev/null",
                "clipboard_tulis": f"printf %s {json.dumps(p1)} | xclip -selection clipboard 2>/dev/null || printf %s {json.dumps(p1)} | wl-copy 2>/dev/null",
                "wifi_info": "nmcli -t -f active,ssid,signal dev wifi 2>/dev/null | grep '^yes' || iwconfig 2>/dev/null",
                "wifi_scan": "nmcli dev wifi list 2>/dev/null | head -n 15",
                "volume_musik": f"pactl set-sink-volume @DEFAULT_SINK@ {p1 if p1.isdigit() else '50'}% 2>/dev/null",
                "tts_bicara": f"espeak {json.dumps(p1 if p1 else 'Halo')} 2>/dev/null || spd-say {json.dumps(p1 if p1 else 'Halo')} 2>/dev/null"
            }
            if aksi in ["senter_on", "senter_off", "getar", "telepon", "sms_kirim"]:
                return f"Aksi '{aksi}' hanya tersedia untuk perangkat ponsel (Android/Termux)."
            cmd = linux_map.get(aksi)
            if not cmd:
                return f"Aksi hardware '{aksi}' belum didukung di lingkungan Linux ini."
            res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=20)
            out = (res.stdout + res.stderr).strip()
            if aksi == "suhu_cpu" and out.isdigit():
                val = int(out)
                return f"Suhu sensor CPU: {(val / 1000.0 if val > 1000 else val):.1f}°C"
            return out[:6000] if out else f"Aksi '{aksi}' berhasil dijalankan."

        elif env_os == "macOS":
            mac_map = {
                "baterai": "pmset -g batt",
                "info_perangkat": "sw_vers && uname -m",
                "notif_kirim": f'osascript -e \'display notification {json.dumps(p2 if p2 else p1)} with title {json.dumps(p1 if p1 else "NEXUS")}\'',
                "clipboard_baca": "pbpaste",
                "clipboard_tulis": f"printf %s {json.dumps(p1)} | pbcopy",
                "volume_musik": f"osascript -e 'set volume output volume {p1 if p1.isdigit() else '50'}'",
                "tts_bicara": f"say {json.dumps(p1 if p1 else 'Halo')}"
            }
            if aksi in ["senter_on", "senter_off", "getar", "telepon", "sms_kirim"]:
                return f"Aksi '{aksi}' hanya tersedia untuk perangkat ponsel (Android/Termux)."
            cmd = mac_map.get(aksi)
            if not cmd:
                return f"Aksi hardware '{aksi}' belum didukung di macOS."
            res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=20)
            return (res.stdout + res.stderr).strip() or f"Aksi '{aksi}' berhasil dijalankan."

        return f"Lingkungan '{env_os}' belum didukung untuk kontrol hardware."
    except Exception as e:
        return f"Kendala saat menjalankan aksi hardware '{aksi}': {str(e)}"
