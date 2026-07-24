# 🛠️ ContextForge (AgentRules)

> **Unified AI Agent Rules Manager — Write Once, Sync Everywhere.**  
> Automatically parse, compile, and sync agent rules (`CLAUDE.md`, `.cursorrules`, `.windsurfrules`, `.mcp.json`) across all your IDEs.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python Version](https://img.shields.io/badge/python-3.9+-blue.svg)](pyproject.toml)

## ✨ Features

- **Single Source of Truth**: Write your project rules in `CLAUDE.md` or a central `.contextforge` configuration.
- **Cross-IDE Sync**: Automatically generate `.cursorrules`, `.windsurfrules`, and `CLAUDE.md` without duplicating maintenance.
- **Rule Audit & Token Analysis**: Detect rule conflicts, duplicate prompts, and token waste before they burn your LLM context.
- **Atomic File Writing**: Zero risk of corrupting existing rule files via atomic file replacement and marker block boundaries.

## ⚡ Quick Start

```bash
# Install locally in development mode
pip install -e .

# Sync CLAUDE.md to Cursor and Windsurf formats
contextforge sync --source CLAUDE.md --target cursor --target windsurf

# Preview changes without modifying files
contextforge sync --dry-run

# Audit rule files for conflicts and token usage
contextforge audit .
```

## 🛠️ CLI Commands

| Command | Description |
|---|---|
| `contextforge sync` | Sync rules from source format to target IDE formats |
| `contextforge audit` | Audit project rule files for conflicts and redundancies |
| `contextforge status` | Show current status of rule files across all IDEs |

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.
