
from pathlib import Path
import torch
import torch.nn.functional as F

from model import AbuyaNexusL
from tokenizer import ByteTokenizer

ROOT = Path(__file__).resolve().parent.parent
DATA_FILE = ROOT / "data" / "sample_corpus.txt"
SAVE_FILE = Path(__file__).resolve().parent / "abuya_nexus_l.pt"

SEQ_LEN = 64
BATCH_SIZE = 8
EPOCHS = 100
LEARNING_RATE = 0.0005

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"Missing dataset: {DATA_FILE}")

    text = DATA_FILE.read_text(encoding="utf-8")
    tokenizer = ByteTokenizer()
    tokens = tokenizer.encode(text)

    while len(tokens) <= SEQ_LEN + 1:
        tokens += tokens

    data = torch.tensor(tokens, dtype=torch.long)

    model = AbuyaNexusL().to(device)
    optimizer = torch.optim.AdamW(
        model.parameters(), lr=LEARNING_RATE
    )

    model.train()

    for epoch in range(EPOCHS):
        total_loss = 0.0

        for _ in range(20):
            starts = torch.randint(
                0, len(data) - SEQ_LEN - 1,
                (BATCH_SIZE,)
            )

            x = torch.stack([
                data[i:i + SEQ_LEN] for i in starts
            ]).to(device)

            y = torch.stack([
                data[i + 1:i + SEQ_LEN + 1] for i in starts
            ]).to(device)

            logits = model(x)

            loss = F.cross_entropy(
                logits.reshape(-1, 256),
                y.reshape(-1)
            )

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()

            total_loss += loss.item()

        print(
            f"Epoch {epoch + 1}/{EPOCHS} "
            f"Loss: {total_loss / 20:.4f}"
        )

    torch.save(model.state_dict(), SAVE_FILE)
    print(f"Model saved to: {SAVE_FILE}")

if __name__ == "__main__":
    main()
