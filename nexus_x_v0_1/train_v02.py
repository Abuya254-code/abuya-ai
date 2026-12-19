"""Training entry point for Abuya Nexus X V0.2, with optional held-out validation."""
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
    return F.l1_loss(prediction[:, 1:] - prediction[:, :-1],
                     target[:, 1:] - target[:, :-1])


def train_step(model, optimizer, tokens, target, motion_weight=0.25):
    optimizer.zero_grad(set_to_none=True)
    prediction = model(tokens)
    pixel_loss = F.l1_loss(prediction, target)
    motion_loss = temporal_difference_loss(prediction, target)
    loss = pixel_loss + motion_weight * motion_loss
    loss.backward()
    torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
    optimizer.step()
    return {"loss": float(loss.detach()),
            "pixel_loss": float(pixel_loss.detach()),
            "motion_loss": float(motion_loss.detach())}


def validate_model(model, loader, device):
    """Return example-weighted pixel and temporal validation losses."""
    model.eval()
    pixel_total = 0.0
    motion_total = 0.0
    examples = 0
    with torch.inference_mode():
        for tokens, target in loader:
            tokens, target = tokens.to(device), target.to(device)
            prediction = model(tokens)
            count = int(tokens.shape[0])
            pixel_total += F.l1_loss(prediction, target).item() * count
            motion_total += temporal_difference_loss(prediction, target).item() * count
            examples += count
    if examples == 0:
        raise ValueError("Validation dataset is empty.")
    return {"pixel_mae": pixel_total / examples,
            "temporal_difference_mae": motion_total / examples}


def main():
    parser = argparse.ArgumentParser(description="Train Abuya Nexus X V0.2.")
    parser.add_argument("--manifest", default="nexus_x_v0_1/data/train.jsonl")
    parser.add_argument("--validation-manifest", default=None)
    parser.add_argument("--output", default="nexus_x_v0_1/checkpoints/nexus_x_v0_2.pt")
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--learning-rate", type=float, default=1e-4)
    parser.add_argument("--frames", type=int, default=8)
    parser.add_argument("--height", type=int, default=32)
    parser.add_argument("--width", type=int, default=32)
    parser.add_argument("--eval-every", type=int, default=10)
    args = parser.parse_args()
    if args.steps < 1 or args.batch_size < 1 or args.learning_rate <= 0 or args.eval_every < 1:
        raise SystemExit("Steps, batch size, learning rate and eval interval must be positive.")

    dataset = NexusXVideoDataset(args.manifest, frames=args.frames,
                                 height=args.height, width=args.width)
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=True)
    validation_loader = None
    if args.validation_manifest:
        validation_data = NexusXVideoDataset(args.validation_manifest,
                                             frames=args.frames,
                                             height=args.height, width=args.width)
        train_paths = {str(p) for r in dataset.records for p in r["frames"]}
        validation_paths = {str(p) for r in validation_data.records for p in r["frames"]}
        if train_paths.intersection(validation_paths):
            raise SystemExit("Training and validation manifests share frame files; separate them first.")
        validation_loader = DataLoader(validation_data, batch_size=args.batch_size,
                                       shuffle=False)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = AbuyaNexusXv02(frames=args.frames, height=args.height,
                           width=args.width).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate)
    step = 0
    best_validation = float("inf")
    best_validation_metrics = None
    model.train()
    while step < args.steps:
        for tokens, target in loader:
            metrics = train_step(model, optimizer, tokens.to(device), target.to(device))
            step += 1
            if step == 1 or step % 10 == 0:
                print(f"step={step}/{args.steps} loss={metrics['loss']:.5f} "
                      f"pixel={metrics['pixel_loss']:.5f} "
                      f"motion={metrics['motion_loss']:.5f} device={device}")
            if validation_loader and (step % args.eval_every == 0 or step == args.steps):
                validation = validate_model(model, validation_loader, device)
                print(f"validation step={step} pixel_mae={validation['pixel_mae']:.5f} "
                      f"temporal_mae={validation['temporal_difference_mae']:.5f}")
                if validation["pixel_mae"] < best_validation:
                    best_validation = validation["pixel_mae"]
                    best_validation_metrics = validation
            model.train()
            if step >= args.steps:
                break

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    checkpoint = {"model_state_dict": model.state_dict(),
                  "frames": args.frames, "height": args.height, "width": args.width,
                  "training_steps": step, "architecture": "abuya_nexus_x_v0_2"}
    if validation_loader:
        checkpoint["best_validation_pixel_mae"] = best_validation
        checkpoint["best_validation_metrics"] = best_validation_metrics
    torch.save(checkpoint, output)
    print(f"Saved V0.2 checkpoint: {output}")


if __name__ == "__main__":
    main()
