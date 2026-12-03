
class ByteTokenizer:
    """Simple UTF-8 byte-level tokenizer."""

    vocab_size = 256

    def encode(self, text):
        return list(text.encode("utf-8"))

    def decode(self, tokens):
        data = bytes(tokens)
        return data.decode("utf-8", errors="replace")


if __name__ == "__main__":
    tokenizer = ByteTokenizer()
    sample = "Hello Abuya AI!"
    encoded = tokenizer.encode(sample)

    print("Original:", sample)
    print("Encoded:", encoded)
    print("Decoded:", tokenizer.decode(encoded))
