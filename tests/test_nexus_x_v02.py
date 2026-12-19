"""Shape and validation tests for the Nexus X V0.2 architecture."""
import unittest

import torch

from nexus_x_v0_1.model_v02 import AbuyaNexusXv02


class NexusXv02Tests(unittest.TestCase):
    def test_output_shape_and_range(self):
        model = AbuyaNexusXv02(frames=6, height=16, width=16)
        tokens = torch.randint(1, 257, (2, 12))
        output = model(tokens)
        self.assertEqual(output.shape, (2, 6, 3, 16, 16))
        self.assertTrue(torch.isfinite(output).all())
        self.assertLessEqual(output.max().item(), 1.0)
        self.assertGreaterEqual(output.min().item(), -1.0)

    def test_text_encoder_returns_one_condition_per_prompt(self):
        model = AbuyaNexusXv02()
        condition = model.encode_text(torch.randint(1, 257, (3, 20)))
        self.assertEqual(condition.shape, (3, 64))

    def test_rejects_wrong_token_dimensions(self):
        model = AbuyaNexusXv02()
        with self.assertRaises(ValueError):
            model(torch.ones(8, dtype=torch.long))

    def test_rejects_invalid_channel_width(self):
        with self.assertRaises(ValueError):
            AbuyaNexusXv02(channels=10)


if __name__ == "__main__":
    unittest.main()
