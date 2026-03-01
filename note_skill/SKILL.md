---
name: obsidian-zettel-vault
description: Obsidian-based Zettelkasten + PARA vault with semantic filenames, freshness tiers, LLM-assisted inbox classification, time-based migration, and index generation via scripts; maintained through Obsidian CLI.
---

# Skill Overview

**Purpose**
- Build an LLM-friendly PARA vault: atomic notes, semantic naming, freshness tiers, auto index.

**When To Use**
- Classify and file notes from 0-Inbox.
- Migrate directories by freshness rules to keep the vault current.
- Generate index.md so LLM can quickly reach current entries.

**PARA Structure**
- 0-Inbox: temporary intake.
- projects: short-term goals (P- subdirectories).
- areas: long-term responsibilities (A- subdirectories).
- resources: reference materials (R- subdirectories).
- archives: mirrored archive of projects/areas/resources.
 
**Directory Semantics**
- projects: goals/stages/deliverables; record tasks, decisions, status; prefix P-.
- areas: long-term domains and best practices; standards and systemic knowledge; prefix A-.
- resources: references for methods, tutorials, external links, memos; prefix R-.
- archives: mirrored archive for outdated or replaced content.
 
**Semantic Filenames**
- Recommended: `YYYYMMDD-module-action[-status].md` or `verb-object-context.md`
- H1 title summarizes core content and key entities
- Avoid generic names like `notes.md`, `document.md`, `today.md`

**Core Constraints**
- Prefer Obsidian CLI for read/write/search/move to preserve links and references.
- Exclude archives and files starting with “⚠️-” or “⬆️-” from the index.

## Workflows

**Inbox Classification (LLM + subdir selection)**
- Read `MODEL`, `BASE_URL`, `API_KEY` from `~/.notes/.env`.
- Provide existing subdirectory lists to the model; expect `category|subdir_name` or `category|NEW`.
- Fallback to local rules if LLM/deps are unavailable.
- Create/move via Obsidian CLI in the chosen subdirectory.

**Maintenance & Index (scripts)**
- Migration (scripts/maintain_notes.py)
  - projects: stale ≥ 30 days → archives/projects
  - areas: stale ≥ 60 days → resources (rename A- → R-)
  - resources: stale ≥ 90 days → archives/resources
  - Use Obsidian CLI for moves/renames
- Index (scripts/update_index.py)
  - Scan projects/areas/resources and generate index.md
  - Projects: filename + H1 (latest first)
  - Areas: filename (latest first)
  - Resources: directory list
- Daily schedule
  - Daily run: classify/clean 0-Inbox, migrate, update index.md
  - Trigger via OS scheduler or CI; scripts accept `-r <root>` to set vault root
- Agent runtime
  - Read `<root>/index.md` on start to load long-term relevant entries
  - Use Obsidian CLI to search/read notes as needed
 
**Live Capture to Inbox (during tasks)**
- Capture key conclusions and reusable snippets to `0-Inbox` based on relevance and importance.
- Use Obsidian CLI to create/append to ensure index and link consistency.
 
 

## Configuration

**LLM**
- Path: `~/.notes/.env`
- Keys: `MODEL | MODEL_NAME`, `BASE_URL | OPENAI_BASE_URL`, `API_KEY | OPENAI_API_KEY`

**Obsidian CLI**
- Manage vault root, workspace, templates via CLI configuration.
 
**Default Storage**
- Default vault root: `~/.notes/vault` (used when `-r/--root` is not provided).
- Scripts auto-create missing PARA subdirectories under this root.

## Commands

- Generate index: `uv run -C note_skill python scripts/update_index.py -r <root>`
- Maintain/migrate: `uv run -C note_skill python scripts/maintain_notes.py -r <root>`
- Enable LLM deps: `uv run -C note_skill --group llm python scripts/maintain_notes.py -r <root>`
- Default root when `-r` is omitted: `~/.notes/vault`.

## Resources

- Scripts: `scripts/maintain_notes.py`, `scripts/update_index.py`
- Index output: `index.md`
- Index output: `index.md`

## Examples

- Project technical document versioning
  - Create/update: `projects/P-AuthService/Design-v2.md` (H1: “AuthService Design v2”)
  - When v3 is ready: move v2 → `archives/projects/P-AuthService/⬆️-v2-Design.md` and keep v3 in `projects/P-AuthService/Design-v3.md`
  - Markers: use `⬆️-` for replaced, `⚠️-` for deprecated; these are excluded from the index
- Project decision log and status
  - `projects/P-AuthService/20260301-Release-Alpha-Decision.md`
  - Keep current decisions in projects; move outdated decisions to `archives/projects/P-AuthService/⬆️-<date>-<topic>.md`
- Area best practices evolution
  - Current: `areas/A-BackendStandards/HTTP-API-Errors.md`
  - When a major revision is adopted: move previous version → `archives/areas/A-BackendStandards/⬆️-v1-HTTP-API-Errors.md` and keep updated file in areas
- Resource references
  - `resources/R-PostgreSQL-Tips/Indexing-Checklist.md`
  - If a checklist becomes obsolete: move → `archives/resources/R-PostgreSQL-Tips/⚠️-Indexing-Checklist.md`
- Inbox capture during tasks
  - Capture: `0-Inbox/20260301-AuthService-RateLimit-Observation.md`
  - Daily maintenance classifies to `projects/P-AuthService` or `areas/resources` based on LLM output and subdir matching
