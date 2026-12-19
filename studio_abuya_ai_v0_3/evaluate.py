"""Estimate next-byte loss on a held-out tail of a text corpus."""
import argparse
from pathlib import Path
import torch
from model import AbuyaNexusL
from tokenizer import ByteTokenizer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="studio_abuya_ai_v0_3/data/corpus.txt")
    parser.add_argument("--checkpoint", default="studio_abuya_ai_v0_3/checkpoints/latest.pt")
    parser.add_argument("--batches", type=int, default=20)
    args = parser.parse_args()

    data_path, checkpoint_path = Path(args.data), Path(args.checkpoint)
    if not data_path.exists() or not checkpoint_path.exists():
        raise SystemExit("Data or checkpoint file is missing.")
    device = "cuda" if torch.cuda.is_available() else "cpu"
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    model = AbuyaNexusL(**checkpoint["config"]).to(device)
    model.load_state_dict(checkpoint["model_state"])
    model.eval()

    ids = torch.tensor(ByteTokenizer().encode(data_path.read_text(encoding="utf-8")), dtype=torch.long)
    block = model.block_size
    split = int(len(ids) * 0.9)
    held_out = ids[split:]
    if len(held_out) < block + 1:
        raise SystemExit("Not enough held-out text. Use a larger corpus.")
    losses = []
    with torch.no_grad():
        for _ in range(args.batches):
            start = torch.randint(0, len(held_out) - block - 1, (1,)).item()
            x = held_out[start:start + block].unsqueeze(0).to(device)
            y = held_out[start + 1:start + block + 1].unsqueeze(0).to(device)
            _, loss = model(x, y)
            losses.append(loss.item())
    mean_loss = sum(losses) / len(losses)
    print(f"Held-out loss: {mean_loss:.4f} | approximate perplexity: {torch.exp(torch.tensor(mean_loss)).item():.2f}")


if __name__ == "__main__":
    main()
