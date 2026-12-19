"""Prepare fixed-length frame samples from a permitted video for Nexus X.

Requires ffmpeg and ffprobe command-line programs to be installed.
The script does not upload clips or call an external generation API.
"""
import argparse
import json
import shutil
import subprocess
from pathlib import Path


def probe_duration(video_path):
    """Return media duration in seconds using ffprobe."""
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(video_path),
        ],
        check=True, capture_output=True, text=True,
    )
    try:
        duration = float(result.stdout.strip())
    except ValueError as error:
        raise ValueError("Could not read a valid video duration.") from error
    if duration <= 0:
        raise ValueError("Video duration must be greater than zero.")
    return duration


def extract_frames(video_path, output_dir, frames=8):
    """Extract exactly the requested number of RGB PNG images."""
    if frames != 8:
        raise ValueError("Nexus X V0.2 currently requires exactly 8 frames per clip.")
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("Both ffmpeg and ffprobe must be installed and on PATH.")

    video_path = Path(video_path).resolve()
    if not video_path.is_file():
        raise FileNotFoundError(f"Video file not found: {video_path}")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    duration = probe_duration(video_path)
    saved = []

    for index in range(frames):
        timestamp = duration * (index + 0.5) / frames
        destination = output_dir / f"frame_{index:04d}.png"
        subprocess.run(
            [
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-ss", f"{timestamp:.6f}", "-i", str(video_path),
                "-frames:v", "1", "-vf",
                "scale=320:320:force_original_aspect_ratio=decrease,"
                "pad=320:320:(ow-iw)/2:(oh-ih)/2", str(destination),
            ],
            check=True, capture_output=True, text=True,
        )
        if not destination.is_file() or destination.stat().st_size == 0:
            raise RuntimeError(f"ffmpeg did not create frame {index}.")
        saved.append(destination)
    return saved


def add_manifest_record(manifest_path, prompt, frame_paths):
    """Append one JSONL record with paths relative to the manifest directory."""
    manifest_path = Path(manifest_path)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    relative_paths = [
        Path(path).resolve().relative_to(manifest_path.parent.resolve()).as_posix()
        for path in frame_paths
    ]
    record = {"prompt": prompt.strip(), "frames": relative_paths}
    with manifest_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record


def main():
    parser = argparse.ArgumentParser(
        description="Extract evenly spaced frames from a video for Nexus X."
    )
    parser.add_argument("--video", required=True, help="Path to a video you own or may use.")
    parser.add_argument("--prompt", required=True, help="A truthful description of the clip.")
    parser.add_argument("--output-dir", default="nexus_x_v0_1/data/frames/clip_001")
    parser.add_argument("--manifest", default="nexus_x_v0_1/data/train.jsonl")
    parser.add_argument("--frames", type=int, default=8)
    args = parser.parse_args()

    if not args.prompt.strip():
        raise SystemExit("Prompt must not be empty.")
    frame_paths = extract_frames(args.video, args.output_dir, args.frames)
    add_manifest_record(args.manifest, args.prompt, frame_paths)
    print(f"Prepared {len(frame_paths)} frames.")
    print(f"Added one dataset record to {args.manifest}.")
    print("Review the images and run audit_dataset.py before training.")


if __name__ == "__main__":
    main()
