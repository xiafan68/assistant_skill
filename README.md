# Note Skill

语言: 中文 | [English](file:///d:/codes/note_skill/README.en.md)

一个基于 Obsidian 的笔记维护技能，遵循 PARA 结构（Projects/Areas/Resources/Archives + 0-Inbox），提供：
- 收件箱智能分类（支持 LLM，可选）
- 项目/领域/资源的时效迁移与归档
- 索引页面生成，便于快速浏览与检索

本技能与 Obsidian 生态配合使用，参考上游说明：
https://github.com/kepano/obsidian-skills/blob/main/README.md

## 功能特性
- PARA 目录自动维护：0-Inbox、projects、areas、resources、archives 自动创建与维护
- 收件箱分类：
  - 优先使用 LLM 将 0-Inbox 内容归类到 projects/areas/resources 对应子目录
  - 未配置 LLM 时使用本地启发式规则进行分类
- 时效迁移：
  - projects：≥30 天无更新 → archives/projects
  - areas：≥60 天无更新 → resources（并将目录前缀 A- 改为 R-）
  - resources：≥90 天无更新 → archives/resources
- 索引生成：聚合 projects/areas/resources/archives 信息到根目录 index.md
- 语义化命名与排除规则：索引中默认排除以 “⚠️-”“⬆️-” 开头的文件或目录

## 安装与环境
- Python ≥ 3.10（见项目配置）
- 依赖管理推荐使用 uv；也可直接用系统 Python 运行脚本
- 可选 LLM 依赖组：langchain-openai、langchain-core

## 快速开始
1. 准备笔记根目录，默认使用 `~/.notes/vault`，也可通过参数指定
2. 维护/迁移（创建 PARA 结构、分类、迁移）：
   - 使用 uv：
     ```
     uv run -C note_skill python scripts/maintain_notes.py -r <你的笔记根目录>
     ```
   - 或直接调用系统 Python：
     ```
     python note_skill/scripts/maintain_notes.py -r <你的笔记根目录>
     ```
   - 启用 LLM（可选）：
     ```
     uv run -C note_skill --group llm python scripts/maintain_notes.py -r <你的笔记根目录>
     ```
3. 生成索引：
   - 使用 uv：
     ```
     uv run -C note_skill python scripts/update_index.py -r <你的笔记根目录>
     ```
   - 或直接调用系统 Python：
     ```
     python note_skill/scripts/update_index.py -r <你的笔记根目录>
     ```

## 配置
- LLM（可选）：在 `~/.notes/.env` 中设置以下键
  - MODEL 或 MODEL_NAME
  - BASE_URL 或 OPENAI_BASE_URL
  - API_KEY 或 OPENAI_API_KEY
- 根目录参数：`-r` 或 `--root` 指定笔记根目录；未提供时默认 `~/.notes/vault`

## 目录结构约定（示例）
```
~/.notes/vault/
├─ 0-Inbox/
├─ projects/
├─ areas/
│  ├─ A-你的领域/
├─ resources/
│  ├─ R-你的资源/
├─ archives/
│  ├─ projects/
│  ├─ resources/
└─ index.md
```

## 开发与参考
- 技能说明与工作流：[note_skill/SKILL.md](file:///d:/codes/note_skill/note_skill/SKILL.md)
- 维护脚本（分类/迁移）：[maintain_notes.py](file:///d:/codes/note_skill/note_skill/scripts/maintain_notes.py)
- 索引脚本：[update_index.py](file:///d:/codes/note_skill/note_skill/scripts/update_index.py)
- 项目配置：*pyproject.toml* 位于 `note_skill/` 目录

## 注意事项
- 语义化命名更有利于后续检索与索引展示
- 以 “⚠️-”“⬆️-” 开头的文件或目录将被索引排除
- 未配置 LLM 时，分类会退化为本地规则，依然可用
