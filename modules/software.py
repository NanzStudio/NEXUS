import os
import re
import time
import shutil
import base64
import hashlib
import secrets
import string
import zipfile
import platform
import urllib.parse
import subprocess
import requests

from modules.hardware import detect_environment, ROOT_REQUIRED_MSG
from modules.backup import create_snapshot, restore_latest_snapshot

def get_full_system_info() -> str:
    env_os, is_root = detect_environment()
    arch = platform.machine()
    kernel = platform.release()
    py_ver = platform.python_version()
    root_status = "Rooted (Superuser)" if is_root else "Non-Root (Standard User)"

    ram_str = "Tidak terbaca"
    try:
        if os.path.exists("/proc/meminfo"):
            with open("/proc/meminfo", "r") as f:
                lines = f.readlines()
            mem = {}
            for line in lines:
                parts = line.split()
                mem[parts[0].rstrip(":")] = int(parts[1])
            total = mem.get("MemTotal", 1) / 1024
            avail = mem.get("MemAvailable", mem.get("MemFree", 0)) / 1024
            used = total - avail
            swap_t = mem.get("SwapTotal", 0) / 1024
            swap_f = mem.get("SwapFree", 0) / 1024
            ram_str = f"{used:.0f} MB / {total:.0f} MB (Swap: {swap_t - swap_f:.0f}/{swap_t:.0f} MB)"
        else:
            res = subprocess.run("vm_stat", shell=True, text=True, capture_output=True)
            if res.returncode == 0:
                ram_str = "macOS Virtual Memory Aktif"
    except Exception:
        pass

    try:
        target_disk = "/data" if os.path.exists("/data") else os.path.expanduser("~")
        total_d, used_d, free_d = shutil.disk_usage(target_disk)
        disk_str = f"{used_d / (1024**3):.1f} GB / {total_d / (1024**3):.1f} GB (Sisa {free_d / (1024**3):.1f} GB)"
    except Exception:
        disk_str = "Tidak terbaca"

    suhu_str = "N/A"
    for p in ["/sys/class/thermal/thermal_zone0/temp", "/sys/class/thermal/thermal_zone1/temp"]:
        if os.path.exists(p):
            try:
                with open(p, "r") as f:
                    v = int(f.read().strip())
                suhu_str = f"{(v / 1000.0 if v > 1000 else v):.1f}°C"
                break
            except Exception:
                pass

    uptime_str = "N/A"
    try:
        res_up = subprocess.run("uptime -p 2>/dev/null || uptime", shell=True, text=True, capture_output=True, timeout=5)
        if res_up.stdout.strip():
            uptime_str = res_up.stdout.strip()
    except Exception:
        pass

    return (
        f"Sistem Operasi : {env_os}\n"
        f"Kernel & CPU   : {kernel} ({arch})\n"
        f"Status Akses   : {root_status}\n"
        f"Versi Python   : {py_ver}\n"
        f"Memori RAM     : {ram_str}\n"
        f"Penyimpanan    : {disk_str}\n"
        f"Suhu Sensor    : {suhu_str}\n"
        f"Waktu Aktif    : {uptime_str}"
    )

def execute_software_action(
    aksi: str,
    target: str = "",
    tujuan: str = "",
    download_dir: str = ".",
    trash_dir: str = ".",
    backup_dir: str = "."
) -> str:
    aksi = aksi.strip().lower()
    p1 = target.strip()
    p2 = tujuan.strip()
    env_os, is_root = detect_environment()

    root_only_software = {
        "kill_sistem_root",
        "mount_rw_root",
        "ubah_dns_sistem_root"
    }
    if aksi in root_only_software:
        if not is_root:
            return ROOT_REQUIRED_MSG
        if aksi == "kill_sistem_root" and p1:
            res = subprocess.run(f"kill -9 {p1}", shell=True, text=True, capture_output=True)
            return res.stderr.strip() or f"Proses PID {p1} dihentikan dengan akses root."
        return f"Aksi root '{aksi}' dijalankan."

    try:
        if aksi == "pulihkan_backup":
            return restore_latest_snapshot(backup_dir)

        elif aksi == "info_sistem_lengkap":
            return get_full_system_info()

        elif aksi == "app_buka":
            if not p1:
                return "Sebutkan nama aplikasi atau paket yang ingin dibuka."
            if env_os == "Termux Android":
                res = subprocess.run(f"monkey -p {p1} -c android.intent.category.LAUNCHER 1", shell=True, text=True, capture_output=True, timeout=15)
                return f"Membuka {p1}: {(res.stdout + res.stderr).strip()}"
            elif env_os == "macOS":
                subprocess.run(f"open -a {shlex_quote(p1)}", shell=True)
                return f"Membuka aplikasi {p1} di macOS."
            else:
                subprocess.Popen(p1, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                return f"Menjalankan {p1} di Linux."

        elif aksi == "app_daftar":
            if env_os == "Termux Android":
                cmd = f"pm list packages -3 | grep -i {p1}" if p1 else "pm list packages -3"
                res = subprocess.run(cmd, shell=True, text=True, capture_output=True, timeout=15)
                return res.stdout.strip()[:6000] or "Tidak ada paket aplikasi ditemukan."
            elif env_os == "macOS":
                res = subprocess.run("ls /Applications", shell=True, text=True, capture_output=True)
                return res.stdout.strip()[:6000]
            else:
                res = subprocess.run("ls /usr/bin | head -n 60", shell=True, text=True, capture_output=True)
                return res.stdout.strip()[:6000]

        elif aksi == "proses_berat":
            res = subprocess.run("ps -eo pid,pcpu,pmem,comm --sort=-pmem 2>/dev/null | head -n 15 || ps aux | head -n 15", shell=True, text=True, capture_output=True, timeout=10)
            return res.stdout.strip()

        elif aksi == "bersih_cache":
            if env_os == "Termux Android":
                subprocess.run("pkg autoclean && pkg clean", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run("rm -rf ~/.cache/*", shell=True, stderr=subprocess.DEVNULL)
            return "Cache lokal berhasil dibersihkan."

        elif aksi == "file_cari":
            folder_cari = os.path.expanduser(p2 if p2 else "~")
            res = subprocess.run(f'find "{folder_cari}" -maxdepth 3 -iname "*{p1}*" 2>/dev/null | head -n 30', shell=True, text=True, capture_output=True, timeout=15)
            return res.stdout.strip() or f"Tidak ditemukan file dengan kata '{p1}'."

        elif aksi == "folder_list":
            src = os.path.expanduser(p1 if p1 else "~")
            res = subprocess.run(f'ls -lhA "{src}"', shell=True, text=True, capture_output=True, timeout=10)
            return res.stdout.strip()[:6000]

        elif aksi == "folder_buat":
            src = os.path.expanduser(p1)
            os.makedirs(src, exist_ok=True)
            return f"Folder '{src}' berhasil dibuat."

        elif aksi == "file_pindah":
            src, dst = os.path.expanduser(p1), os.path.expanduser(p2)
            if not os.path.exists(src):
                return f"Sumber '{src}' tidak ditemukan."
            snap = create_snapshot(src, f"file_pindah ({src} -> {dst})", backup_dir)
            shutil.move(src, dst)
            info_snap = f" [Auto-Backup: {snap}]" if snap else ""
            return f"Berhasil memindahkan '{src}' ke '{dst}'.{info_snap}"

        elif aksi == "file_salin":
            src, dst = os.path.expanduser(p1), os.path.expanduser(p2)
            if not os.path.exists(src):
                return f"Sumber '{src}' tidak ditemukan."
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
            return f"Berhasil menyalin '{src}' ke '{dst}'."

        elif aksi == "file_hapus_aman":
            src = os.path.expanduser(p1)
            if not os.path.exists(src):
                return f"File/folder '{src}' tidak ditemukan."
            snap = create_snapshot(src, f"file_hapus_aman ({src})", backup_dir)
            os.makedirs(trash_dir, exist_ok=True)
            dst = os.path.join(trash_dir, f"{int(time.time())}_{os.path.basename(src)}")
            shutil.move(src, dst)
            info_snap = f" [Auto-Backup: {snap}]" if snap else ""
            return f"'{src}' dipindahkan ke folder karantina ({dst}).{info_snap}"

        elif aksi == "zip_buat":
            src = os.path.expanduser(p1)
            dst = os.path.expanduser(p2 if p2 else f"{src}.zip")
            if not os.path.exists(src):
                return f"Sumber '{src}' tidak ditemukan."
            if os.path.isdir(src):
                base = dst[:-4] if dst.endswith(".zip") else dst
                shutil.make_archive(base, "zip", src)
                return f"Folder '{src}' dikompres ke '{base}.zip'."
            with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.write(src, os.path.basename(src))
            return f"File '{src}' dikompres ke '{dst}'."

        elif aksi == "zip_ekstrak":
            src = os.path.expanduser(p1)
            dst = os.path.expanduser(p2 if p2 else os.path.dirname(src) or ".")
            with zipfile.ZipFile(src, "r") as zf:
                zf.extractall(dst)
            return f"Arsip '{src}' diekstrak ke '{dst}'."

        elif aksi == "hash_file":
            src = os.path.expanduser(p1)
            if not os.path.isfile(src):
                return f"File '{src}' tidak ditemukan."
            h_md5 = hashlib.md5()
            h_sha = hashlib.sha256()
            with open(src, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    h_md5.update(chunk)
                    h_sha.update(chunk)
            return f"MD5: {h_md5.hexdigest()}\nSHA256: {h_sha.hexdigest()}"

        elif aksi == "password_acak":
            panjang = max(8, min(64, int(p1) if p1.isdigit() else 16))
            karakter = string.ascii_letters + string.digits + "@#$%&*"
            pwd = "".join(secrets.choice(karakter) for _ in range(panjang))
            return f"Password acak ({panjang} karakter): {pwd}"

        elif aksi == "base64_encode":
            return base64.b64encode(p1.encode("utf-8")).decode("utf-8")

        elif aksi == "base64_decode":
            return base64.b64decode(p1.encode("utf-8")).decode("utf-8", errors="replace")

        elif aksi == "ping_cek":
            host = p1 if p1 else "8.8.8.8"
            res = subprocess.run(f"ping -c 3 -W 2 {host}", shell=True, text=True, capture_output=True, timeout=15)
            return res.stdout.strip() or f"Host {host} tidak merespons."

        elif aksi == "speedtest_mini":
            mulai = time.time()
            r = requests.get("https://speed.cloudflare.com/__down?bytes=2000000", timeout=20)
            durasi = max(0.01, time.time() - mulai)
            mbps = (len(r.content) * 8) / (durasi * 1_000_000)
            return f"Estimasi kecepatan unduh (uji 2MB): {mbps:.2f} Mbps ({durasi:.2f} detik)."

        elif aksi == "cek_cuaca":
            kota = urllib.parse.quote(p1 if p1 else "Jakarta")
            r = requests.get(f"https://wttr.in/{kota}?format=3", timeout=10)
            return r.text.strip()

        elif aksi == "kalkulator":
            ekspresi = re.sub(r"[^0-9+\-*/().% ]", "", p1)
            hasil = eval(ekspresi, {"__builtins__": None}, {})
            return f"{ekspresi} = {hasil}"

        elif aksi == "waktu_sekarang":
            return time.strftime("%A, %d %B %Y | %H:%M:%S %Z")

        return f"Aksi software '{aksi}' tidak dikenali."
    except Exception as e:
        return f"Kendala pada modul software ({aksi}): {str(e)}"

def shlex_quote(s: str) -> str:
    return "'" + s.replace("'", "'\\''") + "'"
