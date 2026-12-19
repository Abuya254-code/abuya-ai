# Nexus X training manifest

This folder is intentionally empty of video files. Add only video frames you own
or are licensed to use. Each training example is one JSON object per line in
train.jsonl, with a prompt and exactly 8 image paths relative to this folder.

Example (replace paths with your own extracted frames):

{"prompt":"A red kite flying over a green field","frames":["sample_001/frame_00.png","sample_001/frame_01.png","sample_001/frame_02.png","sample_001/frame_03.png","sample_001/frame_04.png","sample_001/frame_05.png","sample_001/frame_06.png","sample_001/frame_07.png"]}

All frames in an example should show the same short clip in chronological order.
The prototype resizes them to 32x32 RGB pixels. Do not add private, sensitive,
or copyrighted material unless you have permission to use it for model training.
