import json
from typing import List, Dict, Any, Optional
from pathlib import Path

from .scanner import FileInfo, CodebaseScanner
from .tokenizer import Tokenizer
from .ast_parser import ASTSignatureExtractor


class PromptFormatter:
    def __init__(self, root_dir: str, tokenizer: Optional[Tokenizer] = None):
        self.root_dir = Path(root_dir).resolve()
        self.tokenizer = tokenizer or Tokenizer()

    def format_prompt(
        self,
        files: List[FileInfo],
        output_format: str = "markdown",
        signatures_only: bool = False,
        include_tree: bool = True,
        max_tokens: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Formats files into a single prompt string.
        Returns a dict containing 'prompt', 'total_tokens', 'file_count', and 'file_stats'.
        """
        formatted_files = []
        total_tokens = 0
        file_stats = []

        scanner = CodebaseScanner(str(self.root_dir))
        file_paths = [f.rel_path for f in files]
        tree_str = scanner.generate_tree(file_paths) if include_tree else ""

        for file in files:
            content = ""
            if not file.is_binary:
                try:
                    with open(file.abs_path, "r", encoding="utf-8", errors="replace") as f:
                        raw_content = f.read()

                    if signatures_only:
                        content = ASTSignatureExtractor.extract_signatures(raw_content, file.extension)
                    else:
                        content = raw_content
                except Exception as e:
                    content = f"[Error reading file: {str(e)}]"
            else:
                content = "[Binary File]"

            file_tokens = self.tokenizer.count_tokens(content)

            # Enforce max token limit if specified
            if max_tokens and (total_tokens + file_tokens > max_tokens):
                remaining = max_tokens - total_tokens
                if remaining > 50:
                    content = content[: remaining * 4] + "\n\n... [TRUNCATED DUE TO MAX TOKENS LIMIT]"
                    file_tokens = remaining
                else:
                    break

            total_tokens += file_tokens
            file_stats.append({
                "path": file.rel_path,
                "tokens": file_tokens,
                "size_bytes": file.size,
                "signatures_only": signatures_only
            })

            formatted_files.append((file.rel_path, content, file.extension))

        # Generate prompt content based on output format
        if output_format.lower() == "xml":
            prompt = self._build_xml_prompt(tree_str, formatted_files)
        elif output_format.lower() == "json":
            prompt = self._build_json_prompt(tree_str, formatted_files, total_tokens)
        else:
            prompt = self._build_markdown_prompt(tree_str, formatted_files)

        # Recalculate prompt tokens including template headers
        final_prompt_tokens = self.tokenizer.count_tokens(prompt)

        return {
            "prompt": prompt,
            "total_tokens": final_prompt_tokens,
            "file_count": len(formatted_files),
            "file_stats": file_stats
        }

    def _build_markdown_prompt(self, tree_str: str, formatted_files: List[tuple]) -> str:
        parts = ["# Codebase Context\n"]

        if tree_str:
            parts.append("## Directory Tree\n```\n" + tree_str + "\n```\n")

        parts.append("## Files\n")
        for rel_path, content, ext in formatted_files:
            lang = ext.lstrip(".") if ext else ""
            parts.append(f"### File: `{rel_path}`\n```{lang}\n{content}\n```\n")

        return "\n".join(parts)

    def _build_xml_prompt(self, tree_str: str, formatted_files: List[tuple]) -> str:
        parts = ["<codebase_context>"]

        if tree_str:
            parts.append("  <directory_structure>\n" + tree_str + "\n  </directory_structure>")

        parts.append("  <files>")
        for rel_path, content, _ in formatted_files:
            escaped_content = content.replace("]]>", "]]&gt;")
            parts.append(f'    <file path="{rel_path}">\n<![CDATA[\n{escaped_content}\n]]>\n    </file>')
        parts.append("  </files>")
        parts.append("</codebase_context>")

        return "\n".join(parts)

    def _build_json_prompt(self, tree_str: str, formatted_files: List[tuple], total_tokens: int) -> str:
        data = {
            "directory_tree": tree_str,
            "total_tokens_estimate": total_tokens,
            "files": [
                {"path": rel_path, "content": content}
                for rel_path, content, _ in formatted_files
            ]
        }
        return json.dumps(data, indent=2)
