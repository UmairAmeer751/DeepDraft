import csv
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "backend"))

from app.services.language_detect import detect_language, language_stats  # noqa: E402


def main() -> int:
    input_path = REPO_ROOT / "docs" / "evaluation" / "language_test_set.csv"
    if not input_path.exists():
        print(f"Input file not found: {input_path}")
        return 1

    today = date.today().isoformat()
    output_path = REPO_ROOT / "docs" / "evidence" / f"language_detect_results_{today}.csv"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    rows_out: list[dict] = []
    class_totals: dict[str, int] = defaultdict(int)
    class_correct: dict[str, int] = defaultdict(int)

    with input_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            text = row["text"]
            expected = row["expected"]
            stats = language_stats(text)
            detected = detect_language(text)
            correct = detected == expected

            class_totals[expected] += 1
            if correct:
                class_correct[expected] += 1

            rows_out.append(
                {
                    "id": row["id"],
                    "expected": expected,
                    "detected": detected,
                    "urdu_ratio": f"{stats['urdu_ratio']:.4f}",
                    "roman_hits": f"{stats['roman_hits']:.4f}",
                    "correct": str(correct).lower(),
                }
            )

    fieldnames = ["id", "expected", "detected", "urdu_ratio", "roman_hits", "correct"]
    with output_path.open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows_out)

    total = sum(class_totals.values())
    total_correct = sum(class_correct.values())
    overall_acc = (total_correct / total * 100) if total else 0.0
    print(f"Overall accuracy: {total_correct}/{total} ({overall_acc:.1f}%)")
    for cls in sorted(class_totals):
        c_tot = class_totals[cls]
        c_ok = class_correct[cls]
        c_acc = (c_ok / c_tot * 100) if c_tot else 0.0
        print(f"  {cls}: {c_ok}/{c_tot} ({c_acc:.1f}%)")
    print(f"Wrote results to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
