import os
import pathspec
from pathlib import Path
from typing import List, Dict, Any, Optional

DEFAULT_IGNORED_DIRS = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__", ".venv", "venv",
    "env", ".env", ".idea", ".vscode", "dist", "build", ".eggs", "*.egg-info",
    ".pytest_cache", ".coverage", "htmlcov", "target", "bin", "obj"
}

DEFAULT_IGNORED_EXTENSIONS = {
    ".pyc", ".pyo", ".pyd", ".so", ".dll", ".exe", ".bin", ".tar", ".gz",
    ".zip", ".7z", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".svg", ".pdf",
    ".woff", ".woff2", ".ttf", ".eot", ".mp3", ".mp4", ".wav", ".avi", ".mov",
    ".db", ".sqlite", ".sqlite3"
}

class FileInfo:
    def __init__(self, rel_path: str, abs_path: str, size: int, extension: str, is_binary: bool = False):
        self.rel_path = rel_path.replace("\\", "/")
        self.abs_path = abs_path
        self.size = size
        self.extension = extension
        self.is_binary = is_binary

    def to_dict(self) -> Dict[str, Any]:
        return {
            "rel_path": self.rel_path,
            "abs_path": self.abs_path,
            "size": self.size,
            "extension": self.extension,
            "is_binary": self.is_binary
        }


class CodebaseScanner:
    def __init__(self, root_dir: str, custom_ignore: Optional[List[str]] = None):
        self.root_dir = Path(root_dir).resolve()
        self.custom_ignore = custom_ignore or []
        self.spec = self._load_gitignore_spec()

    def _load_gitignore_spec(self) -> Optional[pathspec.PathSpec]:
        patterns = list(DEFAULT_IGNORED_DIRS)
        patterns.extend(self.custom_ignore)
        gitignore_path = self.root_dir / ".gitignore"
        if gitignore_path.exists():
            try:
                with open(gitignore_path, "r", encoding="utf-8", errors="ignore") as f:
                    patterns.extend(f.readlines())
            except Exception:
                pass
        try:
            return pathspec.PathSpec.from_lines("gitignore", patterns)
        except Exception:
            return None

    def is_binary(self, file_path: Path) -> bool:
        if file_path.suffix.lower() in DEFAULT_IGNORED_EXTENSIONS:
            return True
        try:
            with open(file_path, "rb") as f:
                chunk = f.read(1024)
                if b"\0" in chunk:
                    return True
        except Exception:
            return True
        return False

    def scan(self) -> List[FileInfo]:
        files: List[FileInfo] = []
        if not self.root_dir.exists():
            return files

        for root, dirs, filenames in os.walk(self.root_dir):
            rel_root = Path(root).relative_to(self.root_dir)

            dirs[:] = [
                d for d in dirs
                if d not in DEFAULT_IGNORED_DIRS and not d.startswith(".")
                and not (self.spec and self.spec.match_file(str(rel_root / d)))
            ]

            for filename in filenames:
                rel_file_path = str(rel_root / filename) if str(rel_root) != "." else filename
                rel_file_path_posix = rel_file_path.replace("\\", "/")

                if self.spec and self.spec.match_file(rel_file_path_posix):
                    continue

                abs_file_path = self.root_dir / rel_file_path
                ext = abs_file_path.suffix.lower()

                if ext in DEFAULT_IGNORED_EXTENSIONS:
                    continue

                try:
                    size = abs_file_path.stat().st_size
                except OSError:
                    continue

                binary = self.is_binary(abs_file_path)
                files.append(FileInfo(
                    rel_path=rel_file_path_posix,
                    abs_path=str(abs_file_path),
                    size=size,
                    extension=ext,
                    is_binary=binary
                ))

        files.sort(key=lambda f: f.rel_path)
        return files

    def generate_tree(self, file_paths: List[str]) -> str:
        """Generates a visual ASCII tree of the scanned file paths."""
        tree: Dict[str, Any] = {}
        for path in file_paths:
            parts = path.split("/")
            curr = tree
            for part in parts[:-1]:
                curr = curr.setdefault(part, {})
            curr[parts[-1]] = None

        def _render(node: Dict[str, Any], prefix: str = "") -> List[str]:
            lines = []
            keys = sorted(node.keys(), key=lambda k: (node[k] is None, k.lower()))
            count = len(keys)
            for i, key in enumerate(keys):
                connector = "└── " if i == count - 1 else "├── "
                sub_prefix = "    " if i == count - 1 else "│   "
                lines.append(f"{prefix}{connector}{key}")
                if isinstance(node[key], dict):
                    lines.extend(_render(node[key], prefix + sub_prefix))
            return lines

        return "\n".join(_render(tree))
