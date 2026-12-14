import os
import json
import time
import shutil

def create_snapshot(target_path: str, action_desc: str, backup_root: str) -> str:
    src = os.path.abspath(os.path.expanduser(target_path))
    if not os.path.exists(src):
        return ""

    home_dir = os.path.abspath(os.path.expanduser("~"))
    if src in ("/", home_dir, "/sdcard", "/storage/emulated/0"):
        return ""

    os.makedirs(backup_root, exist_ok=True)
    snap_id = f"snap_{int(time.time() * 1000)}"
    snap_dir = os.path.join(backup_root, snap_id)
    os.makedirs(snap_dir, exist_ok=True)

    saved_target = os.path.join(snap_dir, "data")
    try:
        if os.path.isdir(src):
            shutil.copytree(src, saved_target, symlinks=True, ignore=shutil.ignore_patterns(".cache", ".npm", "__pycache__", ".nexus_data"))
        else:
            shutil.copy2(src, saved_target)

        manifest = {
            "snap_id": snap_id,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "original_path": src,
            "is_dir": os.path.isdir(src),
            "action": action_desc
        }
        with open(os.path.join(snap_dir, "manifest.json"), "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)

        all_snaps = sorted(
            [d for d in os.listdir(backup_root) if d.startswith("snap_")],
            reverse=True
        )
        for old_snap in all_snaps[15:]:
            shutil.rmtree(os.path.join(backup_root, old_snap), ignore_errors=True)

        return snap_id
    except Exception:
        shutil.rmtree(snap_dir, ignore_errors=True)
        return ""

def list_snapshots(backup_root: str) -> list:
    if not os.path.exists(backup_root):
        return []
    snaps = []
    for d in sorted(os.listdir(backup_root), reverse=True):
        m_path = os.path.join(backup_root, d, "manifest.json")
        if os.path.exists(m_path):
            try:
                with open(m_path, "r", encoding="utf-8") as f:
                    snaps.append(json.load(f))
            except Exception:
                pass
    return snaps

def restore_latest_snapshot(backup_root: str) -> str:
    snaps = list_snapshots(backup_root)
    if not snaps:
        return "Belum ada titik cadangan (auto-backup) yang tersedia untuk dipulihkan."

    latest = snaps[0]
    snap_id = latest["snap_id"]
    orig_path = latest["original_path"]
    is_dir = latest["is_dir"]
    snap_dir = os.path.join(backup_root, snap_id)
    saved_data = os.path.join(snap_dir, "data")

    if not os.path.exists(saved_data):
        return f"Data cadangan untuk {snap_id} tidak ditemukan."

    try:
        os.makedirs(os.path.dirname(orig_path), exist_ok=True)
        if os.path.exists(orig_path):
            if os.path.isdir(orig_path):
                shutil.rmtree(orig_path)
            else:
                os.remove(orig_path)

        if is_dir:
            shutil.copytree(saved_data, orig_path, symlinks=True)
        else:
            shutil.copy2(saved_data, orig_path)

        shutil.rmtree(snap_dir, ignore_errors=True)
        return (
            f"Pemulihan berhasil. '{orig_path}' telah dikembalikan ke kondisi semula "
            f"sebelum aksi '{latest['action']}' ({latest['timestamp']})."
        )
    except Exception as e:
        return f"Gagal memulihkan cadangan: {str(e)}"
