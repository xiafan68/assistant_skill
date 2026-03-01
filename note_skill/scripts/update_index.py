from pathlib import Path
import argparse

EXCLUDE_PREFIXES = ("⚠️-", "⬆️-")

def wiki_link(path: Path, label: str | None = None):
    rel = path.as_posix()
    if label:
        return f"[[{rel}|{label}]]"
    return f"[[{rel}]]"

def md_files(d: Path):
    for p in d.iterdir():
        if p.is_file() and p.suffix.lower() == ".md" and not p.name.startswith(EXCLUDE_PREFIXES):
            yield p

def extract_h1(path: Path) -> str | None:
    try:
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            if line.startswith("# "):
                return line[2:].strip()
    except Exception:
        return None
    return None

def build_projects_files(root: Path):
    d = root / "projects"
    items = []
    if not d.exists():
        return []
    for proj in d.iterdir():
        if not proj.is_dir() or not proj.name.startswith("P-"):
            continue
        for f in md_files(proj):
            items.append((f.stat().st_mtime, f))
    items.sort(reverse=True, key=lambda x: x[0])
    lines = []
    for _, f in items:
        h1 = extract_h1(f)
        title = h1 if h1 else ""
        lines.append(f"- {wiki_link(f, f.name)}：{title}".rstrip("："))
    return lines

def build_areas_files(root: Path):
    d = root / "areas"
    lines = []
    if not d.exists():
        return lines
    for area in sorted(d.iterdir()):
        if not area.is_dir() or not area.name.startswith("A-"):
            continue
        files = sorted(md_files(area), key=lambda p: p.stat().st_mtime, reverse=True)
        for f in files:
            lines.append(f"- {wiki_link(f, f.name)}")
    return lines

def build_resources_dirs(root: Path):
    d = root / "resources"
    lines = []
    if not d.exists():
        return lines
    for res in sorted(d.iterdir()):
        if res.is_dir() and res.name.startswith("R-"):
            lines.append(f"- {wiki_link(res, res.name)}")
    return lines

def build_history_section(root: Path):
    lines = []
    if (root / "archives").exists():
        lines.append(f"- 顶层归档：{wiki_link(root / 'archives')}")
        lines.append(f"- 项目归档：{wiki_link(root / 'archives' / 'projects')}、领域归档：{wiki_link(root / 'archives' / 'areas')}、资源归档：{wiki_link(root / 'archives' / 'resources')}")
    return lines

def build_index(root: Path):
    parts = []
    parts.append("# 笔记总索引")
    parts.append("")
    parts.append("> 本索引由脚本自动生成，仅索引各模块最新内容")
    parts.append("")
    proj_files = build_projects_files(root)
    if proj_files:
        parts.append("## Projects（文件名 + 一级标题，最新在前）")
        parts.extend(proj_files)
        parts.append("")
    area_files = build_areas_files(root)
    if area_files:
        parts.append("## Areas（文件名，最新在前）")
        parts.extend(area_files)
        parts.append("")
    res_dirs = build_resources_dirs(root)
    if res_dirs:
        parts.append("## Resources（目录列表）")
        parts.extend(res_dirs)
        parts.append("")
    history = build_history_section(root)
    if history:
        parts.append("## 历史查询（⚠️ 非最新，需主动进入）")
        parts.extend(history)
        parts.append("")
    return "\n".join(parts).strip() + "\n"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("-r", "--root", help="笔记根目录")
    args = parser.parse_args()
    default_root = Path.home() / ".notes" / "vault"
    root = Path(args.root).expanduser().resolve() if args.root else default_root.resolve()
    content = build_index(root)
    (root / "index.md").write_text(content, encoding="utf-8")

if __name__ == "__main__":
    main()

