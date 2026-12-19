"""Tests for Nexus X V0.2 training and checkpoint inference."""
import tempfile
import unittest
from pathlib import Path

import torch

from nexus_x_v0_1.infer_v02 import encode_prompt, load_generator_v02
from nexus_x_v0_1.model_v02 import AbuyaNexusXv02
from nexus_x_v0_1.train_v02 import train_step, validate_model


class NexusXV02PipelineTests(unittest.TestCase):
    def test_training_step_returns_finite_losses_and_updates_weights(self):
        model = AbuyaNexusXv02(frames=2, height=8, width=8)
        optimizer = torch.optim.AdamW(model.parameters(), lr=1e-4)
        tokens = torch.randint(1, 257, (1, 12))
        target = torch.zeros(1, 2, 3, 8, 8)
        before = model.to_rgb.weight.detach().clone()
        metrics = train_step(model, optimizer, tokens, target)
        self.assertTrue(all(torch.isfinite(torch.tensor(value)) for value in metrics.values()))
        self.assertFalse(torch.equal(before, model.to_rgb.weight.detach()))

    def test_v02_checkpoint_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "nexus_x_v02.pt"
            model = AbuyaNexusXv02(frames=2, height=8, width=8)
            torch.save({
                "model_state_dict": model.state_dict(),
                "frames": 2,
                "height": 8,
                "width": 8,
                "training_steps": 1,
                "architecture": "abuya_nexus_x_v0_2",
            }, path)
            loaded, metadata = load_generator_v02(path, torch.device("cpu"))
            self.assertEqual(loaded.frames, 2)
            self.assertEqual(metadata["architecture"], "abuya_nexus_x_v0_2")
            self.assertFalse(loaded.training)

    def test_rejects_v01_checkpoint(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "wrong.pt"
            model = AbuyaNexusXv02(frames=2, height=8, width=8)
            torch.save({
                "model_state_dict": model.state_dict(),
                "frames": 2, "height": 8, "width": 8,
            }, path)
            with self.assertRaises(ValueError):
                load_generator_v02(path, torch.device("cpu"))

    def test_validation_reports_finite_metrics_and_sets_eval_mode(self):
        model = AbuyaNexusXv02(frames=2, height=8, width=8)
        tokens = torch.randint(1, 257, (1, 12))
        target = torch.zeros(1, 2, 3, 8, 8)
        metrics = validate_model(model, [(tokens, target)], torch.device("cpu"))
        self.assertFalse(model.training)
        self.assertEqual(set(metrics), {"pixel_mae", "temporal_difference_mae"})
        self.assertTrue(all(torch.isfinite(torch.tensor(v)) for v in metrics.values()))

    def test_prompt_encoder_truncates_and_pads(self):
        tokens = encode_prompt("abc", max_tokens=8)
        self.assertEqual(tokens.shape, (1, 8))
        self.assertEqual(tokens[0, :3].tolist(), [98, 99, 100])
        self.assertEqual(tokens[0, 3:].tolist(), [0] * 5)


if __name__ == "__main__":
    unittest.main()
