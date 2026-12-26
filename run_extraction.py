"""Run the model over every PDF in data/pdfs and save its answers.

Usage:  python run_extraction.py --model claude-haiku-5-5
Writes: results/predictions_<model>.csv  (one row per PDF)
        results/raw/<model>/<pdf name>.json  (the model's raw answer, for checking by hand)
"""

import argparse
import csv
import json
import time
from pathlib import Path

import anthropic
from dotenv import load_dotenv

from sds.extract import extract_fields
from sds.schema import FIELDS

# Price per million tokens (input, output), from the Claude models page, Dec 2026. Used only to estimate cost.
# Haiku 5.5's $0.10 input price applies to prompts up to 100,000 tokens; one SDS is well under that.
PRICES = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.00, 10.00)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="claude-haiku-5-5")
    parser.add_argument("--pdf-dir", default="data/pdfs")
    parser.add_argument("--out-dir", default="results")
    args = parser.parse_args()

    load_dotenv()                 # reads ANTHROPIC_API_KEY from .env
    client = anthropic.Anthropic()

    pdfs = sorted(Path(args.pdf_dir).glob("*.pdf"))
    if not pdfs:
        raise SystemExit(f"No PDFs found in {args.pdf_dir}")
    raw_dir = Path(args.out_dir) / "raw" / args.model
    raw_dir.mkdir(parents=True, exist_ok=True)

    rows, total_in, total_out = [], 0, 0
    for pdf in pdfs:
        start = time.time()
        row = {"file": pdf.name}
        try:
            fields, usage = extract_fields(client, pdf, args.model)
            row.update(fields)
            row.update(usage)
            total_in += usage["input_tokens"]
            total_out += usage["output_tokens"]
            (raw_dir / f"{pdf.stem}.json").write_text(json.dumps(fields, indent=2))
            status = "ok"
        except Exception as error:  # keep going: one bad PDF shouldn't stop the run
            row["error"] = str(error)
            status = f"FAILED: {error}"
        row["seconds"] = round(time.time() - start, 1)
        rows.append(row)
        print(f"{pdf.name}: {status} ({row['seconds']}s)")

    out = Path(args.out_dir) / f"predictions_{args.model}.csv"
    columns = ["file"] + FIELDS + ["input_tokens", "output_tokens", "seconds", "error"]
    with open(out, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    failed = sum(1 for r in rows if r.get("error"))
    print(f"\n{len(rows)} PDFs, {failed} failed. Saved {out}")
    if args.model in PRICES:
        price_in, price_out = PRICES[args.model]
        cost = total_in / 1e6 * price_in + total_out / 1e6 * price_out
        print(f"Tokens: {total_in:,} in, {total_out:,} out. Estimated cost: ${cost:.3f}")


if __name__ == "__main__":
    main()
