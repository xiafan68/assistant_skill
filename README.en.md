# Note Skill

Language: English | [中文](file:///d:/codes/note_skill/README.md)

A note maintenance skill built on Obsidian, following the PARA structure (Projects/Areas/Resources/Archives + 0-Inbox). It provides:
- Intelligent inbox classification (LLM-supported, optional)
- Time-based migration and archiving for projects/areas/resources
- Index page generation for quick browsing and retrieval

Works with Obsidian ecosystem; upstream reference:
https://github.com/kepano/obsidian-skills/blob/main/README.md

## Features
- PARA directories auto maintenance: auto-create and maintain 0-Inbox, projects, areas, resources, archives
- Inbox classification:
  - Prefer LLM to categorize 0-Inbox content into proper subdirectories under projects/areas/resources
  - Fallback to local heuristic rules when LLM is not configured
- Time-based migration:
  - projects: no updates for ≥30 days → archives/projects
  - areas: no updates for ≥60 days → resources (and rename prefix A- to R-)
  - resources: no updates for ≥90 days → archives/resources
- Index generation: aggregate projects/areas/resources/archives into root index.md
- Naming and exclude rules: exclude files/dirs starting with “⚠️-” or “⬆️-” from index

## Installation & Environment
- Python ≥ 3.10
- Dependency management recommended: uv; system Python works as well
- Optional LLM group: langchain-openai, langchain-core

## Quick Start
1. Prepare your notes root. Default `~/.notes/vault`, or specify via CLI flag
2. Maintenance/Migration (create PARA, classify, migrate):
   - With uv:
     ```
     uv run -C note_skill python scripts/maintain_notes.py -r <your notes root>
     ```
   - With system Python:
     ```
     python note_skill/scripts/maintain_notes.py -r <your notes root>
     ```
   - Enable LLM (optional):
     ```
     uv run -C note_skill --group llm python scripts/maintain_notes.py -r <your notes root>
     ```
3. Generate index:
   - With uv:
     ```
     uv run -C note_skill python scripts/update_index.py -r <your notes root>
     ```
   - With system Python:
     ```
     python note_skill/scripts/update_index.py -r <your notes root>
     ```

## Configuration
- LLM (optional): set keys in `~/.notes/.env`
  - MODEL or MODEL_NAME
  - BASE_URL or OPENAI_BASE_URL
  - API_KEY or OPENAI_API_KEY
- Root directory: `-r` or `--root` to specify; default `~/.notes/vault`

## Sample Directory Layout
```
~/.notes/vault/
├─ 0-Inbox/
├─ projects/
├─ areas/
│  ├─ A-your-area/
├─ resources/
│  ├─ R-your-resource/
├─ archives/
│  ├─ projects/
│  ├─ resources/
└─ index.md
```

## Development & References
- Skill doc and workflow: [SKILL.md](file:///d:/codes/note_skill/note_skill/SKILL.md)
- Maintenance script (classification/migration): [maintain_notes.py](file:///d:/codes/note_skill/note_skill/scripts/maintain_notes.py)
- Index script: [update_index.py](file:///d:/codes/note_skill/note_skill/scripts/update_index.py)
- Project config: pyproject.toml under `note_skill/`

## Notes
- Semantic naming improves retrieval and index display
- Files/dirs starting with “⚠️-” or “⬆️-” are excluded from index
- Without LLM, classification uses local rules and remains usable
