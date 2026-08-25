import ast
import re

class ASTSignatureExtractor:
    @staticmethod
    def extract_signatures(code: str, file_extension: str) -> str:
        """Extract signatures based on file extension."""
        ext = file_extension.lower()
        if ext == ".py":
            return ASTSignatureExtractor.extract_python_signatures(code)
        elif ext in [".js", ".ts", ".jsx", ".tsx"]:
            return ASTSignatureExtractor.extract_js_ts_signatures(code)
        else:
            return ASTSignatureExtractor.extract_generic_signatures(code)

    @staticmethod
    def extract_python_signatures(code: str) -> str:
        """Extract Python class and function signatures using native ast module."""
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return ASTSignatureExtractor.extract_generic_signatures(code)

        lines = []

        class SignatureVisitor(ast.NodeVisitor):
            def __init__(self):
                self.indent_level = 0

            def _indent(self) -> str:
                return "    " * self.indent_level

            def visit_Module(self, node):
                doc = ast.get_docstring(node)
                if doc:
                    lines.append(f'"""{doc}"""\n')
                self.generic_visit(node)

            def visit_ClassDef(self, node):
                bases = ", ".join(ast.unparse(b) for b in node.bases)
                base_str = f"({bases})" if bases else ""
                lines.append(f"{self._indent()}class {node.name}{base_str}:")
                doc = ast.get_docstring(node)
                if doc:
                    lines.append(f'{self._indent()}    """{doc}"""')

                self.indent_level += 1
                body_visited = False
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.AnnAssign, ast.Assign)):
                        self.visit(item)
                        body_visited = True
                if not body_visited:
                    lines.append(f"{self._indent()}pass")
                self.indent_level -= 1
                lines.append("")

            def visit_FunctionDef(self, node):
                self._visit_func(node, is_async=False)

            def visit_AsyncFunctionDef(self, node):
                self._visit_func(node, is_async=True)

            def _visit_func(self, node, is_async: bool):
                prefix = "async def " if is_async else "def "
                args_str = ast.unparse(node.args)
                returns = f" -> {ast.unparse(node.returns)}" if node.returns else ""
                decorators = [f"{self._indent()}@{ast.unparse(d)}" for d in node.decorator_list]
                for dec in decorators:
                    lines.append(dec)
                lines.append(f"{self._indent()}{prefix}{node.name}({args_str}){returns}:")
                doc = ast.get_docstring(node)
                if doc:
                    lines.append(f'{self._indent()}    """{doc}"""')
                lines.append(f"{self._indent()}    ...")
                lines.append("")

            def visit_Assign(self, node):
                if self.indent_level == 0:
                    try:
                        lines.append(f"{ast.unparse(node)}")
                    except Exception:
                        pass

            def visit_AnnAssign(self, node):
                if self.indent_level <= 1:
                    try:
                        lines.append(f"{self._indent()}{ast.unparse(node)}")
                    except Exception:
                        pass

        visitor = SignatureVisitor()
        visitor.visit(tree)
        return "\n".join(lines).strip()

    @staticmethod
    def extract_js_ts_signatures(code: str) -> str:
        """Extract JavaScript/TypeScript exports, classes, interfaces, and function signatures."""
        output_lines = []
        in_block_comment = False

        sig_patterns = [
            r'^\s*(export\s+)?(default\s+)?(async\s+)?function\s*[\*\s]\s*[\w\$]+\s*\(.*?\)',
            r'^\s*(export\s+)?(class|interface|enum|type)\s+[\w\$]+',
            r'^\s*(public|private|protected|static|async|get|set|\s)+[\w\$]+\s*\(.*?\)',
            r'^\s*(export\s+)?(const|let|var)\s+[\w\$]+\s*=\s*(async\s*)?\(.*?\)\s*=>'
        ]

        for line in code.splitlines():
            stripped = line.strip()

            if "/*" in stripped and "*/" not in stripped:
                in_block_comment = True
                continue
            if in_block_comment:
                if "*/" in stripped:
                    in_block_comment = False
                continue

            if stripped.startswith("//"):
                continue

            for pattern in sig_patterns:
                if re.match(pattern, line):
                    clean_line = line.rstrip(" {")
                    output_lines.append(clean_line + " { ... }")
                    break

        return "\n".join(output_lines) if output_lines else ASTSignatureExtractor.extract_generic_signatures(code)

    @staticmethod
    def extract_generic_signatures(code: str) -> str:
        """Fallback generic signature extractor."""
        lines = code.splitlines()
        result = []
        for line in lines:
            if line and not line.startswith((" ", "\t")):
                result.append(line)
            elif re.match(r'^\s*(def|class|function|fn|pub fn|interface|struct|enum|type)\b', line):
                result.append(line)
        return "\n".join(result[:200]) if result else code[:1000]
