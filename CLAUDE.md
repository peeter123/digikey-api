# CLAUDE.md

@AGENTS.md

## Claude Code specifics

- The OpenSpec skills are in `.claude/skills/` (a copy of `.agents/skills/`); start sessions in this folder so
  they and the hooks load.
- The Stop hook in `.claude/settings.json` runs ruff on changed and untracked hand-written Python files and
  blocks finishing until they pass.
