import os
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel

from ..core.scanner import CodebaseScanner
from ..core.tokenizer import Tokenizer
from ..core.formatter import PromptFormatter

app = FastAPI(title="ContextCraft Studio API", version="0.1.0")

ROOT_DIR: Path = Path(os.getcwd()).resolve()


def set_root_dir(path: str):
    global ROOT_DIR
    ROOT_DIR = Path(path).resolve()


class PackRequest(BaseModel):
    file_paths: List[str]
    output_format: str = "markdown"
    signatures_only: bool = False
    include_tree: bool = True
    max_tokens: Optional[int] = None


@app.get("/api/files")
def get_files():
    """Scans root directory and returns file list with token estimates."""
    scanner = CodebaseScanner(str(ROOT_DIR))
    files = scanner.scan()
    tokenizer = Tokenizer()

    items = []
    total_tokens = 0
    total_size = 0

    for f in files:
        # Quick token estimate
        tokens = tokenizer.estimate_tokens_from_bytes(f.size)
        total_tokens += tokens
        total_size += f.size
        items.append({
            "rel_path": f.rel_path,
            "size": f.size,
            "extension": f.extension,
            "is_binary": f.is_binary,
            "estimated_tokens": tokens
        })

    return {
        "root_dir": str(ROOT_DIR),
        "total_files": len(items),
        "total_size_bytes": total_size,
        "total_estimated_tokens": total_tokens,
        "files": items
    }


@app.post("/api/pack")
def pack_files(req: PackRequest):
    """Packs selected files into a structured LLM prompt."""
    scanner = CodebaseScanner(str(ROOT_DIR))
    all_files = {f.rel_path: f for f in scanner.scan()}

    selected_files = []
    for p in req.file_paths:
        if p in all_files:
            selected_files.append(all_files[p])

    if not selected_files:
        raise HTTPException(status_code=400, detail="No valid files selected for packing.")

    formatter = PromptFormatter(str(ROOT_DIR))
    result = formatter.format_prompt(
        files=selected_files,
        output_format=req.output_format,
        signatures_only=req.signatures_only,
        include_tree=req.include_tree,
        max_tokens=req.max_tokens
    )

    return result


@app.get("/", response_class=HTMLResponse)
def index_page():
    static_dir = Path(__file__).parent / "static"
    index_file = static_dir / "index.html"
    if not index_file.exists():
        return HTMLResponse("<h1>ContextCraft UI Static File Missing</h1>", status_code=404)
    return FileResponse(index_file)
