"""Train Abuya Nexus L V0.3 on a plain-text corpus."""
import argparse
from pathlib import Path

import torch

from model import AbuyaNexusL
from tokenizer import ByteTokenizer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", default="studio_abuya_ai_v0_3/data/corpus.txt")
    parser.add_argument("--steps", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--output", default="studio_abuya_ai_v0_3/checkpoints/latest.pt"
    )
    args = parser.parse_args()

    if args.steps < 1 or args.batch_size < 1 or args.block_size < 2:
        raise SystemExit("--steps and --batch-size must be positive; --block-size must be at least 2.")
    if args.learning_rate <= 0:
        raise SystemExit("--learning-rate must be greater than zero.")

    data_path = Path(args.data)
    if not data_path.is_file():
        raise SystemExit(f"Training file not found: {data_path}")

    text = data_path.read_text(encoding="utf-8")
    encoded = torch.tensor(ByteTokenizer().encode(text), dtype=torch.long)
    if len(encoded) < 2 * (args.block_size + 1):
        raise SystemExit(
            "Corpus is too short for separate training and validation sets. "
            "Add more text or reduce --block-size."
        )

    split = int(len(encoded) * 0.9)
    split = min(max(split, args.block_size + 1), len(encoded) - args.block_size - 1)
    train_data, val_data = encoded[:split], encoded[split:]

    torch.manual_seed(args.seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(args.seed)
    device = "cuda" if torch.cuda.is_available() else "cpu"

    config = {
        "vocab_size": 256,
        "block_size": args.block_size,
        "n_layer": 4,
        "n_head": 4,
        "n_embd": 128,
        "dropout": 0.1,
    }
    model = AbuyaNexusL(**config).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)

    def batch(source):
        starts = torch.randint(
            0, len(source) - args.block_size, (args.batch_size,)
        )
        x = torch.stack([source[i:i + args.block_size] for i in starts]).to(device)
        y = torch.stack(
            [source[i + 1:i + args.block_size + 1] for i in starts]
        ).to(device)
        return x, y

    for step in range(1, args.steps + 1):
        model.train()
        x, y = batch(train_data)
        _, loss = model(x, y)
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()

        if step == 1 or step % 100 == 0 or step == args.steps:
            model.eval()
            with torch.no_grad():
                vx, vy = batch(val_data)
                _, val_loss = model(vx, vy)
            print(
                f"step {step}/{args.steps} "
                f"train_loss={loss.item():.4f} val_loss={val_loss.item():.4f}"
            )

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "model_state": model.state_dict(),
        "config": config,
        "training": {
            "steps": args.steps,
            "batch_size": args.batch_size,
            "learning_rate": args.learning_rate,
            "seed": args.seed,
            "data_file": str(data_path),
            "training_bytes": len(train_data),
            "validation_bytes": len(val_data),
        },
    }
    torch.save(checkpoint, output)
    print(f"Saved checkpoint: {output}")


if __name__ == "__main__":
    main()
