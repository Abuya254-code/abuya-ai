"""Tests for Nexus X checkpoint inference and PNG frame export."""
import sys
import tempfile
import unittest
from pathlib import Path

import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nexus_x_v0_1"))
from infer import encode_prompt, export_frames, load_generator
from model import AbuyaNexusX


class NexusXInferenceTests(unittest.TestCase):
    def test_prompt_encoding_matches_dataset_byte_ids(self):
        tokens = encode_prompt("Abuya")
        expected = [byte + 1 for byte in "Abuya".encode("utf-8")]
        self.assertEqual(tokens.shape, (1, 256))
        self.assertEqual(tokens[0, :len(expected)].tolist(), expected)

    def test_export_writes_numbered_rgb_frames(self):
        with tempfile.TemporaryDirectory() as directory:
            clip = torch.zeros(3, 3, 8, 8)
            output = export_frames(clip, directory)
            files = sorted(output.glob("frame_*.png"))
            self.assertEqual(len(files), 3)
            with Image.open(files[0]) as image:
                self.assertEqual(image.mode, "RGB")
                self.assertEqual(image.size, (8, 8))

    def test_checkpoint_loads_model_metadata(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "test.pt"
            model = AbuyaNexusX(frames=2, height=8, width=8)
            torch.save({
                "model_state_dict": model.state_dict(),
                "frames": 2,
                "height": 8,
                "width": 8,
                "training_steps": 1,
            }, path)
            loaded, metadata = load_generator(path, torch.device("cpu"))
            self.assertEqual(metadata["frames"], 2)
            self.assertEqual(loaded.frames, 2)
            self.assertFalse(loaded.training)


if __name__ == "__main__":
    unittest.main()
