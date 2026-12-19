"""Run a trained Nexus X checkpoint and export its frames as PNG images.

This exports model output for inspection. An untrained checkpoint is not
expected to produce meaningful video.
"""
import argparse
from pathlib import Path

import torch
from PIL import Image

from model import AbuyaNexusX


def encode_prompt(prompt, max_tokens=256):
    """Encode UTF-8 bytes using the same IDs as the training dataset."""
    values = [byte + 1 for byte in prompt.encode("utf-8")[:max_tokens]]
    values = values or [1]
    tokens = torch.zeros(1, max_tokens, dtype=torch.long)
    tokens[0, :len(values)] = torch.tensor(values, dtype=torch.long)
    return tokens


def load_generator(checkpoint_path, device):
    checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    required = {"model_state_dict", "frames", "height", "width"}
    if not isinstance(checkpoint, dict) or not required.issubset(checkpoint):
        raise ValueError("Checkpoint is missing required Nexus X metadata.")

    model = AbuyaNexusX(
        frames=int(checkpoint["frames"]),
        height=int(checkpoint["height"]),
        width=int(checkpoint["width"]),
    ).to(device)
    model.load_state_dict(checkpoint["model_state_dict"])
    model.eval()
    return model, checkpoint


def export_frames(video_tensor, output_dir):
    """Save [frames, 3, height, width] output as numbered RGB PNG files."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    frames = video_tensor.detach().cpu().clamp(-1, 1)

    for index, frame in enumerate(frames):
        pixels = ((frame.permute(1, 2, 0) + 1.0) * 127.5).round()
        image = Image.fromarray(pixels.to(torch.uint8).numpy(), mode="RGB")
        image.save(output_dir / f"frame_{index:04d}.png")

    return output_dir


def main():
    parser = argparse.ArgumentParser(
        description="Generate inspection frames from a trained Nexus X checkpoint."
    )
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--prompt", required=True)
    parser.add_argument("--output", default="nexus_x_output")
    args = parser.parse_args()

    if not args.prompt.strip():
        raise SystemExit("Prompt must not be empty.")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, metadata = load_generator(args.checkpoint, device)
    tokens = encode_prompt(args.prompt.strip()).to(device)

    with torch.inference_mode():
        clip = model(tokens)[0]

    output_dir = export_frames(clip, args.output)
    print(
        f"Exported {metadata['frames']} PNG frames to {output_dir} "
        f"using {device}."
    )
    print("These are model frames, not an MP4 video.")


if __name__ == "__main__":
    main()
