"""Validate a Nexus X JSONL video dataset before training."""
import argparse
import json
from collections import Counter
from pathlib import Path

from PIL import Image, UnidentifiedImageError


EXPECTED_FRAMES = 8


def audit_manifest(manifest_path, expected_frames=EXPECTED_FRAMES):
    """Return (errors, warnings, valid_examples) for a JSONL manifest."""
    manifest_path = Path(manifest_path)
    root = manifest_path.parent
    errors = []
    warnings = []
    valid_examples = 0
    prompts = Counter()

    if not manifest_path.is_file():
        return [f"Manifest not found: {manifest_path}"], warnings, 0

    try:
        lines = manifest_path.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        return [f"Could not read manifest: {error}"], warnings, 0

    for line_number, line in enumerate(lines, start=1):
        if not line.strip():
            continue

        try:
            record = json.loads(line)
        except json.JSONDecodeError as error:
            errors.append(f"Line {line_number}: invalid JSON ({error.msg}).")
            continue

        if not isinstance(record, dict):
            errors.append(f"Line {line_number}: each record must be a JSON object.")
            continue

        prompt = record.get("prompt")
        frames = record.get("frames")
        record_valid = True

        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"Line {line_number}: prompt must be non-empty text.")
            record_valid = False
        else:
            prompts[prompt.strip()] += 1

        if not isinstance(frames, list) or len(frames) != expected_frames:
            actual = len(frames) if isinstance(frames, list) else "not a list"
            errors.append(
                f"Line {line_number}: expected {expected_frames} frame paths; got {actual}."
            )
            record_valid = False
            frames_to_check = frames if isinstance(frames, list) else []
        else:
            frames_to_check = frames

        seen_paths = set()
        for frame_index, item in enumerate(frames_to_check, start=1):
            if not isinstance(item, str) or not item.strip():
                errors.append(
                    f"Line {line_number}, frame {frame_index}: path must be non-empty text."
                )
                record_valid = False
                continue

            frame_path = (root / item).resolve()
            if not frame_path.is_file():
                errors.append(
                    f"Line {line_number}, frame {frame_index}: file not found: {item}"
                )
                record_valid = False
                continue

            if str(frame_path) in seen_paths:
                warnings.append(
                    f"Line {line_number}: the same image path is used more than once."
                )
            seen_paths.add(str(frame_path))

            try:
                with Image.open(frame_path) as image:
                    image.verify()
            except (OSError, UnidentifiedImageError) as error:
                errors.append(
                    f"Line {line_number}, frame {frame_index}: unreadable image "
                    f"{item} ({error})."
                )
                record_valid = False

        if record_valid:
            valid_examples += 1

    for prompt, count in prompts.items():
        if count > 1:
            warnings.append(
                f"Prompt appears {count} times: {prompt[:80]}"
            )

    if valid_examples == 0:
        errors.append("No valid video examples were found.")

    return errors, warnings, valid_examples


def main():
    parser = argparse.ArgumentParser(
        description="Check a Nexus X JSONL manifest and its eight-frame clips."
    )
    parser.add_argument(
        "manifest",
        nargs="?",
        default="data/manifest.jsonl",
        help="Path to the JSONL manifest (default: data/manifest.jsonl).",
    )
    args = parser.parse_args()

    errors, warnings, valid_examples = audit_manifest(args.manifest)

    print(f"Valid examples: {valid_examples}")
    print(f"Warnings: {len(warnings)}")
    print(f"Errors: {len(errors)}")

    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")

    if errors:
        raise SystemExit(1)
    print("Dataset audit passed.")


if __name__ == "__main__":
    main()
