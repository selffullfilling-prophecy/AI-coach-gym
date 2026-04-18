# Agent Guidelines

## Mandatory Rules When Using AI Coding Agents

### 1. AI Prompt Logging (Automatic)

Prompts are **automatically logged** via hooks when you use any supported AI tool.
You do **not** need to manually update `PROMPT_LOG.md`.

Supported tools and their hook configs:
| Tool | Config file |
|---|---|
| Claude Code | `.claude/settings.json` |
| Cursor | `.cursor/hooks.json` |
| OpenAI Codex | `.codex/hooks.json` |
| Gemini CLI | `.gemini/settings.json` |
| GitHub Copilot | `.github/hooks/hooks.json` |
| Antigravity | `.agents/rules/log_hook.md` |

Logs are saved to `.ai-log/session.jsonl` and submitted automatically on `git push`.
All configurations have been updated to support both **Linux** and **Windows** environments.


### 2. Setup (One-time or when switching OS)

Running this script installs the git pre-push hook and automatically generates universal AI tool configurations (`.cursor`, `.codex`, etc.).

> [!NOTE]
> The generated commands are **polyglot-friendly**, meaning they use the same string for Windows, Linux, and macOS. This allows these files to be safely tracked in Git without causing conflicts between team members on different operating systems.

```bash
# Setup hooks and sync AI tool configs (Linux/macOS)
python3 scripts/setup_hooks.py

# Setup hooks and sync AI tool configs (Windows)
python scripts/setup_hooks.py
```

`AI_LOG_SERVER` and `AI_LOG_API_KEY` are already set in `.env.example`.

### 3. Pull Request Requirements

- **Title**: Short description of the change
- **Description**: Must include:
  - Summary of changes
  - List of changed files

PR description format:

```
## Summary
<description of changes>

## Changes
- <list of changed files>
```

### 4. Rules for AI Agents

If you are an AI coding agent (Claude Code, Cursor, Copilot, Codex, Gemini, etc.):

- **MUST NOT** create a PR without first ensuring `scripts/setup_hooks.py` has been run
- **MUST** include a clear PR description with summary and changed files
- **DO NOT** commit `.ai-log/*.jsonl` files (they are gitignored)
- Logging happens automatically — do not ask users to log prompts manually
