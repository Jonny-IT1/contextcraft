"""
ContextCraft — Next-Gen AI Codebase Context Packer & Visual Token Budgeter.
"""

from .core.scanner import CodebaseScanner, FileInfo
from .core.tokenizer import Tokenizer
from .core.ast_parser import ASTSignatureExtractor
from .core.formatter import PromptFormatter
from .api import pack_codebase, get_codebase_stats

__version__ = "0.1.0"

__all__ = [
    "pack_codebase",
    "get_codebase_stats",
    "CodebaseScanner",
    "FileInfo",
    "Tokenizer",
    "ASTSignatureExtractor",
    "PromptFormatter"
]
