
from pathlib import Path
import torch

from model import AbuyaNexusL
from tokenizer import ByteTokenizer

SAVE_FILE = Path(__file__).resolve().parent / "abuya_nexus_l.pt"

device = torch.device(
    "cuda" if torch.cuda.is_available() else "cpu"
)

def main():
    if not SAVE_FILE.exists():
        print("No trained model found. Run train.py first.")
        return

    tokenizer = ByteTokenizer()
    model = AbuyaNexusL().to(device)

    state = torch.load(
        SAVE_FILE,
        map_location=device
    )
    model.load_state_dict(state)
    model.eval()

    prompt = input("You: ")
    tokens = tokenizer.encode(prompt)

    if not tokens:
        tokens = [32]

    x = torch.tensor(
        [tokens[-model.max_length:]],
        dtype=torch.long,
        device=device
    )

    with torch.no_grad():
        for _ in range(100):
            x = x[:, -model.max_length:]
            logits = model(x)
            next_logits = logits[:, -1, :]
            probabilities = torch.softmax(next_logits, dim=-1)

            next_token = torch.multinomial(
                probabilities, num_samples=1
            )

            x = torch.cat([x, next_token], dim=1)

    result = tokenizer.decode(x[0].tolist())
    print("Abuya AI:", result[len(prompt):])

if __name__ == "__main__":
    main()
