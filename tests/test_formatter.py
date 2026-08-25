from contextcraft.core.scanner import FileInfo
from contextcraft.core.formatter import PromptFormatter

def test_markdown_formatter(tmp_path):
    f1_path = tmp_path / "app.py"
    f1_path.write_text("print('app')", encoding="utf-8")
    
    file_info = FileInfo("app.py", str(f1_path), 15, ".py")
    formatter = PromptFormatter(str(tmp_path))
    
    res = formatter.format_prompt([file_info], output_format="markdown", include_tree=True)
    assert "# Codebase Context" in res["prompt"]
    assert "File: `app.py`" in res["prompt"]
    assert res["total_tokens"] > 0
    assert res["file_count"] == 1

def test_xml_formatter(tmp_path):
    f1_path = tmp_path / "app.py"
    f1_path.write_text("print('xml')", encoding="utf-8")
    
    file_info = FileInfo("app.py", str(f1_path), 14, ".py")
    formatter = PromptFormatter(str(tmp_path))
    
    res = formatter.format_prompt([file_info], output_format="xml", include_tree=True)
    assert "<codebase_context>" in res["prompt"]
    assert '<file path="app.py">' in res["prompt"]
