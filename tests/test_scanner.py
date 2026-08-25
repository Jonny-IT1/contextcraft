import os
import pytest
from pathlib import Path
from contextcraft.core.scanner import CodebaseScanner, FileInfo

def test_scanner_scans_files(tmp_path):
    # Create sample files
    (tmp_path / "hello.py").write_text("print('hello')", encoding="utf-8")
    (tmp_path / "README.md").write_text("# Test", encoding="utf-8")
    sub = tmp_path / "subdir"
    sub.mkdir()
    (sub / "nested.js").write_text("console.log('nested')", encoding="utf-8")

    scanner = CodebaseScanner(str(tmp_path))
    files = scanner.scan()

    rel_paths = [f.rel_path for f in files]
    assert "hello.py" in rel_paths
    assert "README.md" in rel_paths
    assert "subdir/nested.js" in rel_paths

def test_scanner_ignores_git_dir(tmp_path):
    git_dir = tmp_path / ".git"
    git_dir.mkdir()
    (git_dir / "HEAD").write_text("ref: refs/heads/main", encoding="utf-8")
    (tmp_path / "main.py").write_text("x = 1", encoding="utf-8")

    scanner = CodebaseScanner(str(tmp_path))
    files = scanner.scan()

    rel_paths = [f.rel_path for f in files]
    assert "main.py" in rel_paths
    assert not any(p.startswith(".git") for p in rel_paths)

def test_tree_generation(tmp_path):
    scanner = CodebaseScanner(str(tmp_path))
    paths = ["src/main.py", "src/utils.py", "README.md"]
    tree = scanner.generate_tree(paths)

    assert "main.py" in tree
    assert "utils.py" in tree
    assert "README.md" in tree
