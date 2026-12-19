"""UTF-8 byte tokenizer used by the Abuya Nexus L prototype."""


class ByteTokenizer:
    vocab_size = 256

    def encode(self, text: str) -> list[int]:
        return list(text.encode("utf-8"))

    def decode(self, tokens: list[int]) -> str:
        return bytes(max(0, min(255, int(token))) for token in tokens).decode(
            "utf-8", errors="replace"
        )
