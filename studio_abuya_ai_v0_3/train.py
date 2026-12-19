"""Train Abuya Nexus L V0.3 on a plain-text corpus."""
import argparse
from pathlib import Path
import torch
from model import AbuyaNexusL
from tokenizer import ByteTokenizer


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default="studio_abuya_ai_v0_3/data/corpus.txt")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    args = parser.parse_args()

    data_path = Path(args.data)
    if not data_path.exists():
        raise SystemExit(f"Training file not found: {data_path}")
    tokenizer = ByteTokenizer()
    encoded = torch.tensor(tokenizer.encode(data_path.read_text(encoding="utf-8")), dtype=torch.long)
    if len(encoded) < args.block_size + 2:
        raise SystemExit("Corpus is too short. Add more text or reduce --block-size.")

    split = max(args.block_size + 1, int(len(encoded) * 0.9))
    train_data = encoded[:split]
    val_data = encoded[split:]
    if len(val_data) < args.block_size + 1:
        val_data = train_data[-(args.block_size + 1):]

    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = AbuyaNexusL(block_size=args.block_size).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)

    def batch(source):
        starts = torch.randint(0, len(source) - args.block_size - 1, (args.batch_size,))
        x = torch.stack([source[i:i + args.block_size] for i in starts]).to(device)
        y = torch.stack([source[i + 1:i + args.block_size + 1] for i in starts]).to(device)
        return x, y

    for step in range(1, args.steps + 1):
        model.train()
        x, y = batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1 or step % 100 == 0:
            model.eval()
            with torch.no_grad():
                vx, vy = batch(val_data)
                _, val_loss = model(vx, vy)
            print(f"step {step}/{args.steps} train_loss={loss.item():.4f} val_loss={val_loss.item():.4f}")

    output = Path("studio_abuya_ai_v0_3/checkpoints/latest.pt")
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "model_state": model.state_dict(),
        "config": {"block_size": args.block_size, "vocab_size": 256,
                   "n_layer": 4, "n_head": 4, "n_embd": 128, "dropout": 0.1}
    }, output)
    print(f"Saved checkpoint: {output}")


if __name__ == "__main__":
    main()
