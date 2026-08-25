from contextcraft.core.tokenizer import Tokenizer

def test_tokenizer_counts_tokens():
    tokenizer = Tokenizer()
    text = "def hello_world():\n    return 'Hello, World!'"
    count = tokenizer.count_tokens(text)
    assert count > 0

def test_tokenizer_empty_string():
    tokenizer = Tokenizer()
    assert tokenizer.count_tokens("") == 0

def test_tokenizer_from_bytes():
    tokenizer = Tokenizer()
    assert tokenizer.estimate_tokens_from_bytes(100) == 25
