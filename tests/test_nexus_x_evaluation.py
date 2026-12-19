import unittest

import torch

from nexus_x_v0_1.evaluate import calculate_metrics


class NexusXEvaluationTests(unittest.TestCase):
    def test_identical_clips_have_zero_error(self):
        clip = torch.zeros(2, 4, 3, 8, 8)
        metrics = calculate_metrics(clip, clip.clone())
        self.assertEqual(metrics["pixel_mae"], 0.0)
        self.assertEqual(metrics["temporal_difference_mae"], 0.0)
        self.assertTrue(torch.isinf(torch.tensor(metrics["psnr_db"])))

    def test_pixel_error_is_measured(self):
        prediction = torch.ones(1, 3, 3, 8, 8)
        target = torch.zeros_like(prediction)
        metrics = calculate_metrics(prediction, target)
        self.assertAlmostEqual(metrics["pixel_mae"], 1.0)
        self.assertGreater(metrics["psnr_db"], 0.0)

    def test_temporal_difference_error_is_measured(self):
        target = torch.zeros(1, 3, 3, 8, 8)
        prediction = target.clone()
        prediction[:, 1:] = 0.5
        metrics = calculate_metrics(prediction, target)
        self.assertGreater(metrics["temporal_difference_mae"], 0.0)

    def test_mismatched_shapes_are_rejected(self):
        with self.assertRaises(ValueError):
            calculate_metrics(torch.zeros(1, 2, 3, 8, 8), torch.zeros(1, 3, 3, 8, 8))

    def test_non_finite_values_are_rejected(self):
        prediction = torch.zeros(1, 2, 3, 8, 8)
        prediction[0, 0, 0, 0, 0] = float("nan")
        with self.assertRaises(ValueError):
            calculate_metrics(prediction, torch.zeros_like(prediction))


if __name__ == "__main__":
    unittest.main()
