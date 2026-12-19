# Abuya Nexus L — V0.3

A small, educational decoder-only language-model prototype. This is a training scaffold, not a pretrained or production-ready assistant.

## Requirements
- Python 3.10+
- PyTorch 2.2+

Install:
`pip install -r studio_abuya_ai_v0_3/requirements.txt`

## Prepare data
Put plain-text training material in `studio_abuya_ai_v0_3/data/corpus.txt`. Use material you own or are allowed to use. The byte tokenizer supports any UTF-8 text but is intentionally simple.

## Train
From the repository root:
`python studio_abuya_ai_v0_3/train.py --data studio_abuya_ai_v0_3/data/corpus.txt`

## Generate
`python studio_abuya_ai_v0_3/generate.py --prompt "Hello Abuya" --checkpoint studio_abuya_ai_v0_3/checkpoints/latest.pt`

## Evaluate
`python studio_abuya_ai_v0_3/evaluate.py --data studio_abuya_ai_v0_3/data/corpus.txt --checkpoint studio_abuya_ai_v0_3/checkpoints/latest.pt`

The scripts automatically use CUDA when available, otherwise CPU. Training a useful language model requires a large, clean dataset and suitable compute. A small phone or short sample corpus will only demonstrate the training pipeline.
