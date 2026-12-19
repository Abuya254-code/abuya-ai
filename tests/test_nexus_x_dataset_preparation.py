"""Tests for Nexus X dataset preparation utilities."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from nexus_x_v0_1.prepare_dataset import add_manifest_record, extract_frames, probe_duration


class NexusXDatasetPreparationTests(unittest.TestCase):
    def test_probe_duration_reads_ffprobe_output(self):
        with patch("nexus_x_v0_1.prepare_dataset.subprocess.run") as run:
            run.return_value.stdout = "12.5\n"
            self.assertEqual(probe_duration("sample.mp4"), 12.5)

    def test_probe_duration_rejects_invalid_output(self):
        with patch("nexus_x_v0_1.prepare_dataset.subprocess.run") as run:
            run.return_value.stdout = "unknown"
            with self.assertRaises(ValueError):
                probe_duration("sample.mp4")

    def test_extract_frames_creates_requested_number(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            video = root / "source.mp4"
            video.write_bytes(b"video placeholder")
            def fake_run(args, **kwargs):
                if args[0] == "ffprobe":
                    class Result:
                        stdout = "4.0"
                    return Result()
                Path(args[-1]).write_bytes(b"png placeholder")
                return None
            with patch("nexus_x_v0_1.prepare_dataset.shutil.which", return_value="/usr/bin/tool"):
                with patch("nexus_x_v0_1.prepare_dataset.subprocess.run", side_effect=fake_run):
                    frames = extract_frames(video, root / "frames", frames=8)
            self.assertEqual(len(frames), 8)
            self.assertTrue(all(path.is_file() for path in frames))

    def test_manifest_paths_are_relative_and_prompt_is_trimmed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            frame_dir = root / "frames"
            frame_dir.mkdir()
            frames = []
            for index in range(8):
                path = frame_dir / f"{index}.png"
                path.write_bytes(b"frame")
                frames.append(path)
            manifest = root / "train.jsonl"
            record = add_manifest_record(manifest, "  A bird flying  ", frames)
            self.assertEqual(record["prompt"], "A bird flying")
            self.assertEqual(record["frames"][0], "frames/0.png")

    def test_rejects_non_eight_frame_clip(self):
        with self.assertRaises(ValueError):
            extract_frames("unused.mp4", "unused", frames=4)


if __name__ == "__main__":
    unittest.main()
