from __future__ import annotations
import shutil
import re
import time
from pathlib import Path
import argparse
import os

try:
    from langchain_openai import ChatOpenAI
    from langchain_core.messages import SystemMessage, HumanMessage
except Exception:
    ChatOpenAI = None
    SystemMessage = None
    HumanMessage = None

EXCLUDE_PREFIXES = ("⚠️-", "⬆️-")

def ensure_dirs(root: Path):
    for name in ["0-Inbox", "projects", "areas", "resources", "archives"]:
        (root / name).mkdir(parents=True, exist_ok=True)
    for name in ["projects", "areas", "resources"]:
        (root / "archives" / name).mkdir(parents=True, exist_ok=True)

def list_category_dirs(root: Path) -> dict[str, list[str]]:
    result: dict[str, list[str]] = {"projects": [], "areas": [], "resources": []}
    d = root / "projects"
    if d.exists():
        for x in sorted(d.iterdir()):
            if x.is_dir() and x.name.startswith("P-"):
                result["projects"].append(x.name)
    d = root / "areas"
    if d.exists():
        for x in sorted(d.iterdir()):
            if x.is_dir() and x.name.startswith("A-"):
                result["areas"].append(x.name)
    d = root / "resources"
    if d.exists():
        for x in sorted(d.iterdir()):
            if x.is_dir() and x.name.startswith("R-"):
                result["resources"].append(x.name)
    return result

def normalize_dirname(name: str) -> str:
    n = name.strip()
    if n.lower().startswith("p-") or n.lower().startswith("a-") or n.lower().startswith("r-"):
        n = n[2:]
    return n.lower()

def match_subdir(cat: str, sub_name: str | None, dir_map: dict[str, list[str]]) -> str | None:
    if not sub_name:
        return None
    candidates = dir_map.get(cat, [])
    target = normalize_dirname(sub_name)
    for c in candidates:
        if normalize_dirname(c) == target:
            return c
    return None

def load_notes_env() -> dict[str, str]:
    env_path = Path.home() / ".notes" / ".env"
    cfg: dict[str, str] = {}
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            v = v.strip().strip('"').strip("'")
            cfg[k.strip()] = v
    return cfg

def build_llm():
    if ChatOpenAI is None or SystemMessage is None or HumanMessage is None:
        return None
    cfg = load_notes_env()
    model = cfg.get("MODEL") or cfg.get("MODEL_NAME")
    base_url = cfg.get("BASE_URL") or cfg.get("OPENAI_BASE_URL")
    api_key = cfg.get("API_KEY") or cfg.get("OPENAI_API_KEY")
    if not (model and api_key):
        return None
    kwargs = {"model": model, "api_key": api_key, "temperature": 0}
    if base_url:
        kwargs["base_url"] = base_url
    try:
        return ChatOpenAI(**kwargs)
    except Exception:
        return None

def llm_detect_category(name: str, h1: str | None, content: str, llm, dir_map: dict[str, list[str]]) -> tuple[str | None, str | None]:
    if llm is None:
        return None, None
    brief = content[:4000]
    proj = "\n".join(dir_map.get("projects", [])) or "(none)"
    areas = "\n".join(dir_map.get("areas", [])) or "(none)"
    res = "\n".join(dir_map.get("resources", [])) or "(none)"
    sys = SystemMessage(content="Classify the note to one category: projects|areas|resources, and choose a subdirectory from provided lists. Output format: category|subdir_name. If no subdir fits, output: category|NEW.")
    usr = HumanMessage(content=f"Filename: {name}\nTitle: {h1 or ''}\nContent:\n{brief}\nProjects:\n{proj}\nAreas:\n{areas}\nResources:\n{res}")
    try:
        resp = llm.invoke([sys, usr])
        out = (resp.content or "").strip().lower()
        cat, sub = None, None
        if "|" in out:
            left, right = out.split("|", 1)
            left = left.strip()
            right = right.strip()
            if left in {"projects", "areas", "resources"}:
                cat = left
                if right and right != "new":
                    sub = right
        else:
            if out in {"projects", "areas", "resources"}:
                cat = out
        return cat, sub
    except Exception:
        return None, None

def read_text_safe(p: Path) -> str:
    try:
        return p.read_text(encoding="utf-8", errors="ignore")
    except Exception:
        return ""

def extract_h1(text: str) -> str | None:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return None

def slugify(name: str) -> str:
    name = re.sub(r"^\d{8,10}[-_]", "", name)
    name = re.sub(r"^[\u4e00-\u9fa5]{2}[-_]", "", name)
    name = re.sub(r"[\s/\\]+", "-", name.strip())
    name = re.sub(r"[^0-9A-Za-z\u4e00-\u9fa5\-]+", "", name)
    return name[:30] if len(name) > 30 else name

def detect_category(name: str, h1: str | None, content: str) -> str:
    n = name.lower()
    t = ((h1 or "") + " " + content[:500]).lower()
    if n.startswith("p-") or " p-" in n:
        return "projects"
    if n.startswith("a-") or " a-" in n:
        return "areas"
    if n.startswith("r-") or " r-" in n:
        return "resources"
    proj_keys = ["项目", "计划", "任务", "迭代", "交付", "上线", "重构", "里程碑"]
    area_keys = ["领域", "规范", "标准", "最佳实践", "维护", "体系", "架构", "原则"]
    res_keys = ["资源", "资料", "教程", "概念", "方法", "技巧", "参考", "链接", "笔记"]
    if any(k in n for k in proj_keys) or any(k in t for k in proj_keys):
        return "projects"
    if any(k in n for k in area_keys) or any(k in t for k in area_keys):
        return "areas"
    return "resources"

def classify_inbox(root: Path):
    inbox = root / "0-Inbox"
    if not inbox.exists():
        return
    llm = build_llm()
    dir_map = list_category_dirs(root)
    for p in sorted(inbox.iterdir()):
        if p.is_dir():
            continue
        if p.name.startswith(EXCLUDE_PREFIXES):
            continue
        text = read_text_safe(p)
        h1 = extract_h1(text)
        llm_cat, llm_sub = llm_detect_category(p.stem, h1, text, llm, dir_map)
        cat = llm_cat or detect_category(p.stem, h1, text)
        chosen_sub = match_subdir(cat, llm_sub, dir_map)
        base = slugify(h1 or p.stem)
        if not base:
            base = "未命名"
        if cat == "projects":
            dest_dir = root / "projects" / (chosen_sub or f"P-{base}")
        elif cat == "areas":
            dest_dir = root / "areas" / (chosen_sub or f"A-{base}")
        else:
            dest_dir = root / "resources" / (chosen_sub or f"R-{base}")
        dest_dir.mkdir(parents=True, exist_ok=True)
        dest = dest_dir / p.name
        i = 1
        while dest.exists():
            dest = dest_dir / f"{p.stem}-{i}{p.suffix}"
            i += 1
        shutil.move(str(p), str(dest))

def dir_stale(dir_path: Path, days: int) -> bool:
    now = time.time()
    cutoff = now - days * 86400
    has_files = False
    for p in dir_path.rglob("*"):
        if p.is_file():
            st = p.stat()
            ts = max(st.st_atime, st.st_mtime)
            has_files = True
            if ts >= cutoff:
                return False
    return has_files

def migrate_by_freshness(root: Path):
    projects = root / "projects"
    areas = root / "areas"
    resources = root / "resources"
    archives = root / "archives"
    if projects.exists():
        for d in projects.iterdir():
            if d.is_dir() and d.name.startswith("P-") and dir_stale(d, 30):
                dest = archives / "projects" / d.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.move(str(d), str(dest))
    if areas.exists():
        for d in areas.iterdir():
            if d.is_dir() and d.name.startswith("A-") and dir_stale(d, 60):
                new_name = "R-" + d.name[2:] if d.name.startswith("A-") else d.name
                dest = resources / new_name
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.move(str(d), str(dest))
    if resources.exists():
        for d in resources.iterdir():
            if d.is_dir() and d.name.startswith("R-") and dir_stale(d, 90):
                dest = archives / "resources" / d.name
                dest.parent.mkdir(parents=True, exist_ok=True)
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.move(str(d), str(dest))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-r", "--root", help="笔记根目录")
    args = parser.parse_args()
    default_root = Path.home() / ".notes" / "vault"
    root = Path(args.root).expanduser().resolve() if args.root else default_root.resolve()
    ensure_dirs(root)
    classify_inbox(root)
    migrate_by_freshness(root)

if __name__ == "__main__":
    main()
