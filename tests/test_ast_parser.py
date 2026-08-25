from contextcraft.core.ast_parser import ASTSignatureExtractor

def test_python_ast_extraction():
    code = """
class Calculator:
    \"\"\"Docstring for calculator.\"\"\"
    def add(self, a: int, b: int) -> int:
        result = a + b
        return result

def standalone_func(x: str) -> None:
    print(x)
"""
    signatures = ASTSignatureExtractor.extract_signatures(code, ".py")
    assert "class Calculator:" in signatures
    assert "def add(self, a: int, b: int) -> int:" in signatures
    assert "def standalone_func(x: str) -> None:" in signatures
    assert "result = a + b" not in signatures
    assert "print(x)" not in signatures

def test_js_ts_signature_extraction():
    code = """
export function calculateSum(a, b) {
    const total = a + b;
    return total;
}
export class UserRegistry {
    constructor() {
        this.users = [];
    }
}
"""
    signatures = ASTSignatureExtractor.extract_signatures(code, ".ts")
    assert "function calculateSum(a, b)" in signatures
    assert "class UserRegistry" in signatures
    assert "const total = a + b;" not in signatures
