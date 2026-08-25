<div align="center">

# 📦 ContextCraft

### *Next-Gen AI Codebase Context Packer & Visual Token Budgeter*

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Build Status](https://img.shields.io/badge/build-passing-brightgreen.svg)](#)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**ContextCraft** packs your repositories into clean, token-optimized context prompts tailored for LLMs (*Gemini 1.5/2.0, Claude 3.5, ChatGPT, DeepSeek*). Use it via **CLI**, **Web Dashboard**, or as a **Python SDK Library** in your own AI agents!

[Features](#-key-features) • [Python SDK](#-python-sdk-usage) • [Quick Start](#-quick-start) • [Web Dashboard](#-interactive-web-dashboard) • [License](#-license)

</div>

---

## ⚡ Key Features

- ✂️ **AST Signature Pruning**: Extract class and function signatures while stripping implementation bodies (saves **70%–90%** of tokens).
- 🐍 **Python SDK / Library API**: Import `contextcraft` directly into your custom AI agents, LangChain, AutoGen, or CrewAI workflows.
- 🔀 **Git-Diff Mode**: Pack only modified or staged git files (`contextcraft pack --git-diff`).
- 📊 **Real-Time Token Budgeting**: Accurately counts tokens per file (`tiktoken`) so you never hit context limits unexpectedly.
- 🎨 **Dual Interface**: Lightning-fast CLI + sleek dark-mode local Web Dashboard (`contextcraft ui`).
- 📁 **Git-Aware Filtering**: Respects `.gitignore` and auto-filters binaries and build artifacts.
- 📄 **Multi-Format Output**: Markdown, XML (`<file path="...">`), or structured JSON prompts.

```
┌─────────────────┐      ┌──────────────────────────┐      ┌──────────────────┐
│  Codebase Dir   │ ───► │   ContextCraft Engine    │ ───► │  LLM Context     │
│ (.py, .ts, etc) │      │ (Scanner + AST + Tokens) │      │ (Markdown / XML) │
└─────────────────┘      └──────────────────────────┘      └──────────────────┘
```

---

## 🐍 Python SDK Usage (Integration in Other Projects)

`ContextCraft` can be imported directly into other Python projects or AI agents:

```python
import contextcraft

# 1. Pack a repository into a token-optimized markdown prompt string
prompt = contextcraft.pack_codebase(
    root_dir="./my_project",
    output_format="markdown", # "markdown", "xml", or "json"
    signatures_only=True,     # AST Pruning (strip function bodies)
    max_tokens=100000
)

# Pass directly to your LLM API call
# response = openai.chat.completions.create(model="gpt-4o", messages=[{"role": "user", "content": prompt}])

# 2. Get repository token stats
stats = contextcraft.get_codebase_stats("./my_project")
print(f"Total Files: {stats['total_files']} | Est. Tokens: {stats['total_estimated_tokens']}")
```

---

## 🚀 Installation & Quick Start

### Installation

```bash
pip install contextcraft
```

Or for local development:

```bash
git clone https://github.com/example/contextcraft.git
cd contextcraft
pip install -e .[dev]
```

### CLI Quick Start

```bash
# Pack codebase to clipboard
contextcraft pack . --copy

# Pack only git modified files
contextcraft pack . --git-diff -o changes.md

# View token breakdown table
contextcraft stats .

# Launch local interactive Web Dashboard
contextcraft ui .
```

---

## 💻 CLI Reference

```
Usage: contextcraft [OPTIONS] COMMAND [ARGS]...

Commands:
  pack   Packs codebase into a single AI-ready context prompt.
  stats  Displays a token breakdown summary table of the codebase.
  ui     Launches local interactive Web UI Dashboard.
```

### `pack` Options

| Flag | Long Flag | Description | Default |
| :--- | :--- | :--- | :--- |
| `-o` | `--output` | Output file path to save packed prompt | `stdout` |
| `-f` | `--format` | Output format (`markdown`, `xml`, `json`) | `markdown` |
| `-s` | `--signatures-only` | Extract AST signatures only (omit function bodies) | `False` |
| `-g` | `--git-diff` | Pack only modified or untracked git files | `False` |
| `-m` | `--max-tokens` | Set maximum token budget limit | `None` |
| `-c` | `--copy` | Copy generated prompt directly to clipboard | `False` |
| | `--no-tree` | Exclude ASCII directory tree from prompt | `False` |

---

## 🧪 Running Tests

```bash
pytest
```

---

## 📄 License

Distributed under the **MIT License**. See `LICENSE` for more information.
