"""Training entry point for the Abuya Nexus X V0.2 architecture."""
import argparse
from pathlib import Path

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

try:
    from .dataset import NexusXVideoDataset
    from .model_v02 import AbuyaNexusXv02
except ImportError:
    from dataset import NexusXVideoDataset
    from model_v02 import AbuyaNexusXv02


def temporal_difference_loss(prediction, target):
    return F.l1_loss(
        prediction[:, 1:] - prediction[:, :-1],
        target[:, 1:] - target[:, :-1],
    )


def train_step(model, optimizer, tokens, target, motion_weight=0.25):
    optimizer.zero_grad(set_to_none=True)
    prediction = model(tokens)
    pixel_loss = F.l1_loss(prediction, target)
    motion_loss = temporal_difference_loss(prediction, target)
    loss = pixel_loss + motion_weight * motion_loss
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step()
    return {
        "loss": float(loss.detach()),
        "pixel_loss": float(pixel_loss.detach()),
        "motion_loss": float(motion_loss.detach()),
    }


def main():
    parser = argparse.ArgumentParser(description="Train Abuya Nexus X V0.2.")
    parser.add_argument("--manifest", default="nexus_x_v0_1/data/train.jsonl")
    parser.add_argument("--output", default="nexus_x_v0_1/checkpoints/nexus_x_v0_2.pt")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--frames", type=int, default=8)
    parser.add_argument("--height", type=int, default=32)
    parser.add_argument("--width", type=int, default=32)
    args = parser.parse_args()
    if args.steps < 1 or args.batch_size < 1 or args.learning_rate <= 0:
        raise SystemExit("Steps, batch size and learning rate must be positive.")

    dataset = NexusXVideoDataset(
        args.manifest, frames=args.frames, height=args.height, width=args.width
    )
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AbuyaNexusXv02(
        frames=args.frames, height=args.height, width=args.width
    ).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)

    step = 0
    model.train()
    while step < args.steps:
        for tokens, target in loader:
            metrics = train_step(
                model, optimizer, tokens.to(device), target.to(device)
            )
            step += 1
            if step == 1 or step % 10 == 0:
                print(
                    f"step={step}/{args.steps} loss={metrics['loss']:.5f} "
                    f"pixel={metrics['pixel_loss']:.5f} "
                    f"motion={metrics['motion_loss']:.5f} device={device}"
                )
            if step >= args.steps:
                break

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    torch.save({
        "model_state_dict": model.state_dict(),
        "frames": args.frames,
        "height": args.height,
        "width": args.width,
        "training_steps": step,
        "architecture": "abuya_nexus_x_v0_2",
    }, output)
    print(f"Saved V0.2 checkpoint: {output}")


if __name__ == "__main__":
    main()
