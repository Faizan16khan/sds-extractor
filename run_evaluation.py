"""Compare the model's answers with your hand-labelled answers and print accuracy per field.

Usage:  python run_evaluation.py --predictions results/predictions_claude-haiku-5-5.csv
Writes: results/errors_<model>.csv  (every wrong answer, for the error analysis)
"""

import argparse
import csv
from pathlib import Path

from sds.evaluate import score
from sds.schema import FIELDS


def read_csv(path):
    """{file name: {field: value}}. Empty cells stay "" and count as "not stated"."""
    with open(path, newline="", encoding="utf-8-sig") as f:
        return {row["file"]: {k: row.get(k, "") for k in FIELDS} for row in csv.DictReader(f)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--labels", default="data/labels.csv")
    args = parser.parse_args()

    labels = read_csv(args.labels)
    with open(args.predictions, newline="", encoding="utf-8-sig") as f:
        # Rows where the API call failed have an error and no answers: leave them out so they count as wrong.
        predictions = {row["file"]: row for row in csv.DictReader(f) if not row.get("error")}

    rows, summary = score(predictions, labels)

    print(f"{'field':<18}{'correct':>10}{'accuracy':>10}")
    for field, s in summary.items():
        print(f"{field:<18}{s['correct']:>5}/{s['total']:<4}{s['accuracy']:>10.1%}")

    model = Path(args.predictions).stem.replace("predictions_", "")
    errors = Path(args.predictions).parent / f"errors_{model}.csv"
    with open(errors, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["file", "field", "predicted", "labelled"])
        writer.writeheader()
        for r in rows:
            if not r["correct"]:
                writer.writerow({k: r[k] for k in ["file", "field", "predicted", "labelled"]})
    print(f"\nWrong answers saved to {errors}")


if __name__ == "__main__":
    main()
