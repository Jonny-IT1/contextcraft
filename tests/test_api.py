import pytest
import contextcraft

def test_sdk_pack_codebase(tmp_path):
    (tmp_path / "main.py").write_text("def run():\n    print('ok')", encoding="utf-8")
    (tmp_path / "utils.py").write_text("def help():\n    pass", encoding="utf-8")

    prompt = contextcraft.pack_codebase(str(tmp_path), output_format="markdown")
    assert "# Codebase Context" in prompt
    assert "main.py" in prompt
    assert "utils.py" in prompt

def test_sdk_pack_codebase_signatures(tmp_path):
    code = "class Server:\n    def start(self):\n        pass"
    (tmp_path / "server.py").write_text(code, encoding="utf-8")

    prompt = contextcraft.pack_codebase(str(tmp_path), signatures_only=True)
    assert "class Server:" in prompt

def test_sdk_get_codebase_stats(tmp_path):
    (tmp_path / "app.py").write_text("x = 42\n", encoding="utf-8")
    stats = contextcraft.get_codebase_stats(str(tmp_path))
    assert stats["total_files"] == 1
    assert stats["total_estimated_tokens"] >= 0
