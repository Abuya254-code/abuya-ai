# Abuya Nexus X — V0.1

## Purpose

This folder starts the independent Nexus X video-model research track. It does
not call a third-party video API and does not use pretrained model weights.

## First architecture prototype

`model.py` contains a small text-conditioned 3D convolutional generator:

- Input: UTF-8 byte-token IDs, shaped `[batch, sequence]`.
- Text conditioning: learned token embeddings and masked mean pooling.
- Video generator: learned spatiotemporal seed, 3D convolutions and temporal/
  spatial upsampling.
- Output: a tensor shaped `[batch, frames, 3, height, width]`, in [-1, 1].

The default output is only 8 frames at 32×32 pixels. This is a research
scaffold, not a trained or useful video generator. Random initial weights
produce noise-like output. It does not understand natural language yet, keep
characters consistent, create HD video, or export MP4 files.

## Why start this small?

A full text-to-video model needs large licensed video datasets, substantial
compute, temporal training objectives, evaluation and careful safety work.
This tiny prototype lets us verify the basic tensor architecture before
attempting larger models. It is not realistic to train a high-quality
two-minute video model on a phone.

## V0.2 architecture experiment

`model_v02.py` adds learned temporal-position embeddings and text-conditioned
residual 3D blocks. The text condition modulates feature channels in each
block, rather than being added only once at the initial seed. This gives the
model a clearer mechanism for representing prompt information across the clip.

V0.2 is a separate architecture from V0.1, so V0.1 checkpoints cannot be
loaded into it. It is still untrained and outputs low-resolution tensors, not
finished videos. The automated tests check tensor shape, value range and input
validation; they do not establish visual quality or prompt understanding.

## Preparing a dataset from your own clips

Install ffmpeg and ffprobe on the computer or server where dataset preparation will run. Then extract eight evenly spaced frames from a video you own or have permission to use:

```bash
python nexus_x_v0_1/prepare_dataset.py --video path/to/your_clip.mp4 --prompt "A dog running across a grassy field"
```

The tool saves PNG frames under `nexus_x_v0_1/data/frames/clip_001` and appends a record to `nexus_x_v0_1/data/train.jsonl`. Change `--output-dir` for each new clip so existing frames are not overwritten. Describe the clip accurately, inspect the extracted frames, and run the dataset audit before training. Keep validation clips in a separate manifest and do not put the same clip in both training and validation sets.

### Held-out validation during V0.2 training

Prepare a second manifest containing different clips from the training set, for example `nexus_x_v0_1/data/validation.jsonl`. Then run:

```bash
python nexus_x_v0_1/train_v02.py --manifest nexus_x_v0_1/data/train.jsonl --validation-manifest nexus_x_v0_1/data/validation.jsonl --steps 100 --eval-every 10
```

The trainer checks that the manifests do not reference the same frame files and reports pixel MAE and temporal-difference MAE at the requested interval. It stores the best observed validation metrics in checkpoint metadata, while saving the final model weights. These are low-level frame diagnostics, not proof that the generated clip is realistic or follows its prompt. Use distinct source clips for training and validation; the overlap check cannot detect two different files copied from the same original clip.

## V0.2 training and inference

V0.2 has its own training and inference entry points. It uses the same JSONL
clip manifest described above, but saves a separately labelled V0.2 checkpoint.

Train after preparing the dataset:

```bash
python nexus_x_v0_1/train_v02.py --manifest nexus_x_v0_1/data/train.jsonl --steps 100
```

Export inspection frames:

```bash
python nexus_x_v0_1/infer_v02.py --checkpoint nexus_x_v0_1/checkpoints/nexus_x_v0_2.pt --prompt "A red kite flying over a green field" --output nexus_x_v02_output
```

V0.1 and V0.2 checkpoints are not interchangeable. Keep validation clips
separate from training clips. A successful training run only means the
optimization code ran; it does not guarantee convincing or prompt-faithful
video. No sample dataset or trained checkpoint is included in this repository.

## Training, inference and evaluation

The dataset manifest is JSON Lines. Each record contains a non-empty `prompt`
string and a `frames` array with exactly eight image paths relative to the
manifest file. Use only video frames you own or are licensed to use. See
`data/README.md` for the format and audit command.

Train a small experiment after preparing a manifest:

```bash
python nexus_x_v0_1/train.py --manifest nexus_x_v0_1/data/train.jsonl --steps 100
```

Export model frames from a trained checkpoint:

```bash
python nexus_x_v0_1/infer.py --checkpoint nexus_x_v0_1/checkpoints/nexus_x_v0_1.pt --prompt "A red kite flying over a green field" --output nexus_x_output
```

Evaluate on a separate held-out manifest (not the training clips):

```bash
python nexus_x_v0_1/evaluate.py --checkpoint nexus_x_v0_1/checkpoints/nexus_x_v0_1.pt --manifest nexus_x_v0_1/data/validation.jsonl
```

The evaluator reports pixel MAE, temporal-difference MAE and PSNR. These
metrics help compare experiments on the same validation clips; they do not
prove that a video looks realistic or follows its prompt.

## Next milestones

1. Prepare a small, permitted train/validation dataset.
2. Run a tiny training experiment and record the hardware/time requirements.
3. Compare checkpoints on the same held-out validation clips.
4. Improve temporal coherence and prompt conditioning based on evidence.
5. Add video encoding/export only after the model can produce meaningful clips.

Do not describe Nexus X as generating real videos until trained weights produce
coherent clips and an end-to-end test successfully exports a playable file.
