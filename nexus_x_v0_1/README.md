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

## Next milestones

1. Add a documented video dataset format and data validation.
2. Implement a small training loop and temporal consistency objective.
3. Train and evaluate on a tiny, permitted sample dataset.
4. Measure quality and resource needs before scaling.
5. Add video encoding/export only after the model can produce meaningful clips.

Do not describe Nexus X as generating real videos until trained weights produce
coherent clips and an end-to-end test successfully exports a playable file.
