"""Check the structure and basic quality signals in Abuya Nexus L training text."""
import argparse
import re
from collections import Counter
from pathlib import Path


def audit(text: str) -> dict:
    questions = []
    answers = []
    missing_answers = 0
    pending_question = None

    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line.startswith("Question:"):
            if pending_question is not None:
                missing_answers += 1
            pending_question = line[len("Question:"):].strip()
            questions.append(pending_question)
        elif line.startswith("Answer:") and pending_question is not None:
            answer = line[len("Answer:"):].strip()
            answers.append(answer)
            if not answer:
                missing_answers += 1
            pending_question = None

    if pending_question is not None:
        missing_answers += 1

    normalized = [re.sub(r"\s+", " ", q.casefold()).strip() for q in questions]
    counts = Counter(normalized)
    duplicates = sorted(q for q, count in counts.items() if q and count > 1)
    empty_questions = sum(not q for q in questions)

    return {
        "characters": len(text),
        "lines": len(text.splitlines()),
        "question_entries": len(questions),
        "answer_entries": len(answers),
        "missing_or_empty_answers": missing_answers,
        "empty_questions": empty_questions,
        "duplicate_question_texts": len(duplicates),
        "duplicate_examples": duplicates[:10],
    }


def main():
    parser = argparse.ArgumentParser(description="Audit the Abuya Nexus L text corpus.")
    parser.add_argument(
        "--data",
        default="studio_abuya_ai_v0_3/data/corpus.txt",
        help="Path to the UTF-8 corpus file",
    )
    args = parser.parse_args()

    path = Path(args.data)
    if not path.is_file():
        raise SystemExit(f"Corpus file not found: {path}")

    report = audit(path.read_text(encoding="utf-8"))
    print("Abuya Nexus L corpus audit")
    for key, value in report.items():
        print(f"{key}: {value}")

    if report["question_entries"] == 0:
        raise SystemExit("Audit failed: no Question: entries were found.")
    if report["missing_or_empty_answers"] or report["empty_questions"]:
        raise SystemExit("Audit failed: incomplete or empty Q&A entries were found.")
    if report["duplicate_question_texts"]:
        raise SystemExit("Audit warning: duplicate question text was found.")
    print("Audit passed: basic Q&A structure checks are clean.")


if __module__ == "__main__":
    main()
