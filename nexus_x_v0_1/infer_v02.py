"""Inference and PNG export for Abuya Nexus X V0.2 checkpoints."""
import argparse
from pathlib import Path

import torch
from PIL import Image

try:
    from .model_v02 import AbuyaNexusXv02
except ImportError:
    from model_v02 import AbuyaNexusXv02


def encode_prompt(prompt, max_tokens=256):
    values = [byte + 1 for byte in prompt.encode("utf-8")[:max_tokens]] or [1]
    tokens = torch.zeros(1, max_tokens, dtype=torch.long)
    tokens[0, :len(values)] = torch.tensor(values, dtype=torch.long)
    return tokens


def load_generator_v02(checkpoint_path, device):
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    required = {"model_state_dict", "frames", "height", "width"}
    if not isinstance(checkpoint, dict) or not required.issubset(checkpoint):
        raise ValueError("Checkpoint is missing required V0.2 metadata.")
    if checkpoint.get("architecture") != "abuya_nexus_x_v0_2":
        raise ValueError("This is not an Abuya Nexus X V0.2 checkpoint.")
    model = AbuyaNexusXv02(
        frames=int(checkpoint["frames"]),
        height=int(checkpoint["height"]),
        width=int(checkpoint["width"]),
    ).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, checkpoint


def export_frames(video_tensor, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    for index, frame in enumerate(video_tensor.detach().cpu().clamp(-1, 1)):
        pixels = ((frame.permute(1, 2, 0) + 1.0) * 127.5).round()
        Image.fromarray(pixels.to(torch.uint8).numpy(), mode="RGB").save(
            output_dir / f"frame_{index:04d}.png"
        )
    return output_dir


def main():
    parser = argparse.ArgumentParser(description="Export frames from a trained V0.2 checkpoint.")
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", default="nexus_x_v02_output")
    args = parser.parse_args()
    if not args.prompt.strip():
        raise SystemExit("Prompt must not be empty.")
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, metadata = load_generator_v02(args.checkpoint, device)
    tokens = encode_prompt(args.prompt.strip()).to(device)
    with torch.inference_mode():
        clip = model(tokens)[0]
    output = export_frames(clip, args.output)
    print(f"Exported {metadata['frames']} PNG frames to {output} on {device}.")
    print("These are model frames, not an MP4 video.")


if __name__ == "__main__":
    main()
