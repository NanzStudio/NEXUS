import os
import re
import json
import requests

def _skills_meta_path(skills_dir: str) -> str:
    return os.path.join(skills_dir, "skills_meta.json")

def load_skills_meta(skills_dir: str) -> dict:
    os.makedirs(skills_dir, exist_ok=True)
    meta_path = _skills_meta_path(skills_dir)
    if os.path.exists(meta_path):
        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_skills_meta(skills_dir: str, meta: dict):
    os.makedirs(skills_dir, exist_ok=True)
    with open(_skills_meta_path(skills_dir), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=2)

def _github_to_raw_candidates(url: str) -> list:
    url = url.strip().rstrip("/")
    # Jika sudah raw URL langsung
    if "raw.githubusercontent.com" in url:
        return [url]

    # Jika URL mengarah ke file blob di GitHub
    m_blob = re.match(r"https?://github\.com/([^/]+)/([^/]+)/blob/([^/]+)/(.+)", url)
    if m_blob:
        user, repo, branch, path = m_blob.groups()
        return [f"https://raw.githubusercontent.com/{user}/{repo}/{branch}/{path}"]

    # Jika URL mengarah ke folder tree di GitHub
    m_tree = re.match(r"https?://github\.com/([^/]+)/([^/]+)/tree/([^/]+)/(.+)", url)
    if m_tree:
        user, repo, branch, path = m_tree.groups()
        base = f"https://raw.githubusercontent.com/{user}/{repo}/{branch}/{path.rstrip('/')}"
        return [f"{base}/SKILL.md", f"{base}/skill.md", f"{base}/README.md", f"{base}/prompt.txt"]

    # Jika URL repo utama
    m_repo = re.match(r"https?://github\.com/([^/]+)/([^/]+)", url)
    if m_repo:
        user, repo = m_repo.groups()
        repo = repo.removesuffix(".git")
        candidates = []
        for branch in ("main", "master"):
            base = f"https://raw.githubusercontent.com/{user}/{repo}/{branch}"
            candidates.extend([
                f"{base}/SKILL.md",
                f"{base}/skill.md",
                f"{base}/SYSTEM_PROMPT.md",
                f"{base}/prompt.txt",
                f"{base}/README.md",
            ])
        return candidates

    return [url]

def install_skill_from_url(skills_dir: str, url: str, custom_name: str = "") -> tuple:
    os.makedirs(skills_dir, exist_ok=True)
    candidates = _github_to_raw_candidates(url)
    headers = {"User-Agent": "NEXUS-Skill-Loader/1.1"}

    for cand in candidates:
        try:
            res = requests.get(cand, headers=headers, timeout=15)
            if res.status_code == 200 and len(res.text.strip()) > 20:
                raw_name = custom_name.strip()
                if not raw_name:
                    parts = [p for p in url.rstrip("/").split("/") if p]
                    raw_name = parts[-1].removesuffix(".git").removesuffix(".md") if parts else "custom_skill"
                safe_name = re.sub(r"[^a-zA-Z0-9_-]", "_", raw_name).lower()
                file_path = os.path.join(skills_dir, f"{safe_name}.md")

                content = res.text.strip()
                if len(content) > 15000:
                    content = content[:15000] + "\n...[dipotong agar hemat token]..."

                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(content)

                meta = load_skills_meta(skills_dir)
                meta[safe_name] = {
                    "name": safe_name,
                    "source": cand,
                    "enabled": True,
                    "size": len(content),
                }
                save_skills_meta(skills_dir, meta)
                return True, f"Skill '{safe_name}' berhasil dipasang dari {cand} ({len(content)} karakter)."
        except Exception:
            continue

    return False, "Gagal mengunduh skill. Pastikan URL repo GitHub publik dan berisi SKILL.md / README.md / file teks."

def list_skills(skills_dir: str) -> list:
    meta = load_skills_meta(skills_dir)
    return list(meta.values())

def toggle_skill(skills_dir: str, name: str) -> tuple:
    meta = load_skills_meta(skills_dir)
    if name not in meta:
        return False, f"Skill '{name}' tidak ditemukan."
    meta[name]["enabled"] = not meta[name].get("enabled", True)
    save_skills_meta(skills_dir, meta)
    status = "AKTIF" if meta[name]["enabled"] else "NONAKTIF"
    return True, f"Skill '{name}' sekarang {status}."

def remove_skill(skills_dir: str, name: str) -> tuple:
    meta = load_skills_meta(skills_dir)
    if name not in meta:
        return False, f"Skill '{name}' tidak ditemukan."
    del meta[name]
    save_skills_meta(skills_dir, meta)
    fp = os.path.join(skills_dir, f"{name}.md")
    if os.path.exists(fp):
        os.remove(fp)
    return True, f"Skill '{name}' berhasil dihapus."

def get_active_skills_prompt(skills_dir: str) -> str:
    meta = load_skills_meta(skills_dir)
    blocks = []
    for name, info in meta.items():
        if not info.get("enabled", True):
            continue
        fp = os.path.join(skills_dir, f"{name}.md")
        if os.path.exists(fp):
            try:
                with open(fp, "r", encoding="utf-8", errors="replace") as f:
                    txt = f.read().strip()
                if txt:
                    blocks.append(f"[SKILL AKTIF: {name}]\n{txt}")
            except Exception:
                pass
    if not blocks:
        return ""
    return "\n\nINSTRUKSI SKILL TAMBAHAN (TERPASANG DARI REPO):\n" + "\n\n".join(blocks)
