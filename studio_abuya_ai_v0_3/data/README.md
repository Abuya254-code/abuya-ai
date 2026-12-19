# Training data for Abuya Nexus L V0.3

Create a UTF-8 plain-text file named `corpus.txt` in this folder before training.

Use text that you wrote yourself or have permission to use. Do not include private information, passwords, personal records, or copyrighted books/articles copied without permission.

Start with a small clean collection of examples and expand it gradually. Include varied, well-written material that matches the language tasks you want the model to learn. The prototype uses a byte tokenizer, so it learns from raw text rather than labeled question-and-answer pairs.

The training script expects enough text for its configured block size. If it reports that the corpus is too short, add more text or lower `--block-size`.

Example command from the repository root:

`python studio_abuya_ai_v0_3/train.py --data studio_abuya_ai_v0_3/data/corpus.txt --steps 100`

A small dataset is only suitable for a learning experiment; it will not produce a capable general-purpose assistant.
