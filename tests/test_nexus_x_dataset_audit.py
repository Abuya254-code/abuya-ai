"""Unit tests for the Nexus X dataset auditor."""
import json
import tempfile
import unittest
from pathlib import Path
import sys

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "nexus_x_v0_1"))
from audit_dataset import audit_manifest


class NexusXDatasetAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.manifest = self.root / "manifest.jsonl"

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_manifest(self, records):
        self.manifest.write_text(
            "".join(json.dumps(record) + "\n" for record in records),
            encoding="utf-8",
        )

    def make_frames(self, count=8):
        paths = []
        for index in range(count):
            name = f"frame_{index}.png"
            Image.new("RGB", (8, 8), (index, index, index)).save(self.root / name)
            paths.append(name)
        return paths

    def test_valid_eight_frame_clip_passes(self):
        self.write_manifest([{"prompt": "A small red car", "frames": self.make_frames()}])
        errors, warnings, valid = audit_manifest(self.manifest)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(valid, 1)

    def test_wrong_frame_count_is_reported(self):
        self.write_manifest([{"prompt": "A moving train", "frames": self.make_frames(7)}])
        errors, _, valid = audit_manifest(self.manifest)
        self.assertEqual(valid, 0)
        self.assertTrue(any("expected 8 frame paths" in item for item in errors))

    def test_missing_image_is_reported(self):
        self.write_manifest([{
            "prompt": "A moving train",
            "frames": [f"missing_{index}.png" for index in range(8)],
        }])
        errors, _, valid = audit_manifest(self.manifest)
        self.assertEqual(valid, 0)
        self.assertTrue(any("file not found" in item for item in errors))

    def test_invalid_json_is_reported(self):
        self.manifest.write_text("{not json}\n", encoding="utf-8")
        errors, _, valid = audit_manifest(self.manifest)
        self.assertEqual(valid, 0)
        self.assertTrue(any("invalid JSON" in item for item in errors))

    def test_duplicate_prompt_is_warning(self):
        frames = self.make_frames()
        self.write_manifest([
            {"prompt": "A blue bicycle", "frames": frames},
            {"prompt": "A blue bicycle", "frames": frames},
        ])
        errors, warnings, valid = audit_manifest(self.manifest)
        self.assertEqual(errors, [])
        self.assertEqual(valid, 2)
        self.assertTrue(any("Prompt appears 2 times" in item for item in warnings))


if __name__ == "__main__":
    unittest.main()
