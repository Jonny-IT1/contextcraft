import subprocess
from pathlib import Path
from typing import List, Dict, Any, Optional

from .core.scanner import CodebaseScanner, FileInfo
from .core.tokenizer import Tokenizer
from .core.formatter import PromptFormatter


def pack_codebase(
    root_dir: str = ".",
    output_format: str = "markdown",
    signatures_only: bool = False,
    max_tokens: Optional[int] = None,
    include_tree: bool = True,
    custom_ignore: Optional[List[str]] = None,
    git_diff_only: bool = False
) -> str:
    """
    Programmatic Python SDK function to pack a codebase directory into an AI-ready prompt string.

    Args:
        root_dir: Target directory path (default: current directory).
        output_format: Output format ('markdown', 'xml', or 'json').
        signatures_only: If True, extracts AST signatures only (omit function/class bodies).
        max_tokens: Optional maximum token budget ceiling.
        include_tree: If True, includes ASCII directory tree visualization.
        custom_ignore: Additional ignore glob patterns.
        git_diff_only: If True, packs only modified or untracked git files.

    Returns:
        Formatted prompt string ready for LLM consumption.
    """
    target = Path(root_dir).resolve()
    scanner = CodebaseScanner(str(target), custom_ignore=custom_ignore)
    files = scanner.scan()

    if git_diff_only:
        files = _filter_git_diff_files(str(target), files)

    tokenizer = Tokenizer()
    formatter = PromptFormatter(str(target), tokenizer=tokenizer)

    res = formatter.format_prompt(
        files=files,
        output_format=output_format,
        signatures_only=signatures_only,
        include_tree=include_tree,
        max_tokens=max_tokens
    )

    return res["prompt"]


def get_codebase_stats(root_dir: str = ".") -> Dict[str, Any]:
    """
    Returns summary statistics and per-file token estimations for a directory.
    """
    target = Path(root_dir).resolve()
    scanner = CodebaseScanner(str(target))
    files = scanner.scan()
    tokenizer = Tokenizer()

    items = []
    total_tokens = 0
    total_bytes = 0

    for f in files:
        tokens = tokenizer.estimate_tokens_from_bytes(f.size)
        total_tokens += tokens
        total_bytes += f.size
        items.append({
            "rel_path": f.rel_path,
            "size_bytes": f.size,
            "extension": f.extension,
            "is_binary": f.is_binary,
            "estimated_tokens": tokens
        })

    return {
        "root_dir": str(target),
        "total_files": len(items),
        "total_size_bytes": total_bytes,
        "total_estimated_tokens": total_tokens,
        "files": items
    }


def _filter_git_diff_files(root_dir: str, files: List[FileInfo]) -> List[FileInfo]:
    """Filters scanned files to keep only git modified/untracked files."""
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=root_dir,
            capture_output=True,
            text=True,
            check=True
        )
        changed_paths = set()
        for line in res.stdout.splitlines():
            if len(line) > 3:
                filepath = line[3:].strip().replace("\\", "/")
                changed_paths.add(filepath)
        if changed_paths:
            return [f for f in files if f.rel_path in changed_paths]
    except Exception:
        pass
    return files
