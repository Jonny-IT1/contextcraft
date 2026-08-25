from typing import Optional

try:
    import tiktoken
    HAS_TIKTOKEN = True
except ImportError:
    HAS_TIKTOKEN = False


class Tokenizer:
    def __init__(self, model_name: str = "gpt-4o"):
        self.model_name = model_name
        self.encoder = None
        if HAS_TIKTOKEN:
            try:
                self.encoder = tiktoken.encoding_for_model(model_name)
            except Exception:
                try:
                    self.encoder = tiktoken.get_encoding("cl100k_base")
                except Exception:
                    self.encoder = None

    def count_tokens(self, text: str) -> int:
        if not text:
            return 0
        if self.encoder:
            try:
                return len(self.encoder.encode(text, disallowed_special=()))
            except Exception:
                pass
        # Fallback estimation: average ~4 characters per token in code/English
        return max(1, len(text) // 4)

    def estimate_tokens_from_bytes(self, size_bytes: int) -> int:
        return max(0, size_bytes // 4)
