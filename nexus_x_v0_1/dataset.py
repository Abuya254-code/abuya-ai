"""Dataset utilities for the Nexus X V0.1 research prototype."""
import json
from pathlib import Path

import torch
from PIL import Image
from torch.utils.data import Dataset


class NexusXVideoDataset(Dataset):
    """Load small, fixed-length RGB clips described by a JSONL manifest."""

    def __init__(self, manifest_path, frames=8, height=32, width=32):
        self.manifest_path = Path(manifest_path)
        self.root = self.manifest_path.parent
        self.frames = frames
        self.height = height
        self.width = width
        if not self.manifest_path.is_file():
            raise FileNotFoundError(f"Manifest not found: {self.manifest_path}")

        self.records = []
        for line_number, line in enumerate(
            self.manifest_path.read_text(encoding="utf-8").splitlines(), start=1
        ):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(
                    f"Invalid JSON on manifest line {line_number}: {error}"
                ) from error
            prompt = record.get("prompt")
            paths = record.get("frames")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError(f"Line {line_number}: prompt must be non-empty text.")
            if not isinstance(paths, list) or len(paths) != frames:
                raise ValueError(
                    f"Line {line_number}: frames must contain exactly {frames} image paths."
                )
            resolved = [(self.root / item).resolve() for item in paths]
            for path in resolved:
                if not path.is_file():
                    raise FileNotFoundError(
                        f"Line {line_number}: frame image not found: {path}"
                    )
            self.records.append({"prompt": prompt.strip(), "frames": resolved})

        if not self.records:
            raise ValueError("Manifest contains no video examples.")

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        record = self.records[index]
        token_ids = [min(256, byte + 1) for byte in record["prompt"].encode("utf-8")]
        token_ids = token_ids[:256] or [1]
        tokens = torch.zeros(256, dtype=torch.long)
        tokens[:len(token_ids)] = torch.tensor(token_ids, dtype=torch.long)

        images = []
        for path in record["frames"]:
            with Image.open(path) as image:
                image = image.convert("RGB").resize((self.width, self.height))
                pixels = torch.tensor(list(image.getdata()), dtype=torch.float32)
                pixels = pixels.view(self.height, self.width, 3).permute(2, 0, 1)
                images.append(pixels / 127.5 - 1.0)
        clip = torch.stack(images, dim=0)
        return tokens, clip
