"""Evaluate a Nexus X checkpoint against held-out reference clips.

Metrics are pixel/temporal diagnostics, not a measure of semantic or
human-perceived video quality.
"""
import argparse
import math

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

try:
    from .dataset import NexusXVideoDataset
    from .infer import load_generator
except ImportError:  # Support direct execution from this folder.
    from dataset import NexusXVideoDataset
    from infer import load_generator


def calculate_metrics(prediction, target):
    """Return pixel MAE, temporal-difference MAE and PSNR for matching clips."""
    if prediction.shape != target.shape:
        raise ValueError(
            f"Prediction and target shapes must match: "
            f"{tuple(prediction.shape)} != {tuple(target.shape)}"
        )
    if prediction.ndim != 5 or prediction.shape[1] < 2:
        raise ValueError("Expected clips shaped [batch, frames>=2, channels, height, width].")
    if not torch.isfinite(prediction).all() or not torch.isfinite(target).all():
        raise ValueError("Prediction and target must contain only finite values.")

    pixel_mae = F.l1_loss(prediction, target).item()
    pred_motion = prediction[:, 1:] - prediction[:, :-1]
    target_motion = target[:, 1:] - target[:, :-1]
    temporal_mae = F.l1_loss(pred_motion, target_motion).item()
    mse = F.mse_loss(prediction, target).item()
    psnr = float("inf") if mse == 0 else 20.0 * math.log10(2.0 / math.sqrt(mse))
    return {
        "pixel_mae": pixel_mae,
        "temporal_difference_mae": temporal_mae,
        "psnr_db": psnr,
    }


def evaluate_model(model, loader, device):
    """Evaluate every batch and return example-weighted average metrics."""
    model.eval()
    totals = {"pixel_mae": 0.0, "temporal_difference_mae": 0.0, "psnr_db": 0.0}
    examples = 0
    with torch.inference_mode():
        for tokens, target in loader:
            tokens = tokens.to(device)
            target = target.to(device)
            prediction = model(tokens)
            metrics = calculate_metrics(prediction, target)
            count = int(tokens.shape[0])
            for key in totals:
                totals[key] += metrics[key] * count
            examples += count

    if examples == 0:
        raise ValueError("Evaluation dataset is empty.")
    return {key: value / examples for key, value in totals.items()}


def main():
    parser = argparse.ArgumentParser(
        description="Evaluate a trained Nexus X checkpoint on a held-out manifest."
    )
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--batch-size", type=int, default=1)
    args = parser.parse_args()
    if args.batch_size < 1:
        raise SystemExit("Batch size must be positive.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, metadata = load_generator(args.checkpoint, device)
    dataset = NexusXVideoDataset(
        args.manifest,
        frames=int(metadata["frames"]),
        height=int(metadata["height"]),
        width=int(metadata["width"]),
    )
    loader = DataLoader(dataset, batch_size=args.batch_size, shuffle=False)
    metrics = evaluate_model(model, loader, device)
    print(f"Evaluated {len(dataset)} clips on {device}.")
    for name, value in metrics.items():
        print(f"{name}={value:.6f}" if math.isfinite(value) else f"{name}=infinity")
    print("Compare checkpoints on the same held-out clips; lower MAE is better.")


if __name__ == "__main__":
    main()
