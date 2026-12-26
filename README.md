# SDS Extractor: reading chemical safety data sheets with an LLM, and measuring how often it's right

A **Safety Data Sheet (SDS)** is the 10–50 page document every chemical ships with: hazards, transport
rules, physical properties. People copy facts out of them by hand into inventory and compliance systems.

This project sends SDS PDFs to Claude, pulls out six facts as structured JSON (product name, CAS number,
GHS signal word, UN number, melting point, pH), and **grades the answers against hand-made labels**.
Most LLM-extraction demos stop at "it pulled some values out". This one measures how often it's right,
and digs into every disagreement.

## Results

**Model:** Claude Haiku 5.5 · **Test set:** 12 SDS PDFs (lithium compounds and brine-processing chemicals)
from 6 suppliers · **Checks:** 12 sheets × 6 fields = 72

| Field | Correct |
|---|---|
| product_name | 12/12 |
| cas_number | 12/12 |
| signal_word | 12/12 |
| un_number | 12/12 |
| melting_point_c | 12/12 |
| ph | 12/12 |
| **Overall** | **72/72** |

- **First pass: 69/72 (95.8%).** All 3 disagreements were traced to mistakes in the *human* labels, not the
  model (see Error analysis). After correcting those 3 cells against the PDF text: **72/72**.
- **No invented values.** 15 of the 72 cells are not stated on the sheet (8 UN numbers, 4 pH values,
  3 melting points). The model returned `null` for all 15, instead of filling in a plausible number.
- **Cost and speed:** 301,816 input + 1,097 output tokens = **$0.031 for all 12 sheets**
  (about $0.0026 per sheet, roughly $2.60 per 1,000 sheets at $0.10 / $0.50 per million tokens).
  1.0–5.2 seconds per sheet (mean 2.4 s).

**What 72/72 does not mean.** This is a small test. With 0 errors in 72 checks, the "rule of three" puts the
95% upper bound on the true error rate at about 3/72 ≈ **4% per field**. And six fields from the same sheet
aren't independent, so the real uncertainty is wider than 72 checks suggest. The honest claim is
"72/72 on a 12-sheet test set", not "100% accurate".

## Error analysis

### The 3 first-pass disagreements were all labelling errors

| Sheet | Field | Model | First label | What Section 9 of the sheet says | Verdict |
|---|---|---|---|---|---|
| Sodium carbonate (Lab Alley) | melting_point_c | 851 | empty | `Melting Point/Range 851 °C (1,564 °F)` | Label missed it |
| Sodium carbonate (Lab Alley) | ph | 12 | empty | `pH > 12` → 12 under the rules | Label missed it |
| Lithium sulfate (Spectrum) | melting_point_c | 845 | 859 | `845-859°C`: a range, rule says lower bound | Label applied the rule wrongly |

**Lesson:** hand labels aren't automatically ground truth. 3 of 72 (4%) were wrong: two values sat deep in
an 11-page sheet, and one range was misread. So every disagreement was checked against the source PDF before
blaming either side, and the original labels are kept unchanged in `data/labels_original.csv` for audit.

### The labelling rules had to be fixed before labelling started

The first draft rule for CAS number was "the component with the highest concentration". For a 31%
hydrochloric acid solution, that component is **water** (69%). Model and labeller would both have followed
the bad rule, and the score would have looked fine while measuring the wrong thing. The rule became "the
chemical the product is named after, never water", updated in the model's instructions and in the
labelling guide at the same time.

### Evidence the model reads the sheet instead of answering from memory

The lithium carbonate sheet states a melting point of **618 °C**; textbooks give **723 °C**. The model
returned 618, the sheet's value.

### Some ambiguity is in the task itself

pH was reported at different strengths (5%, 50 g/L, 100 g/L), and as `<1`, `5–7` or `ca. 6`. The score
depends on conventions for these (inequality → the number, range → lower bound), so the conventions are
written down in `data/LABELING.md` and given word-for-word to the model.

## How it works

1. **Read the PDF.** Each sheet goes to the Claude API as a PDF document block (`sds/extract.py`).
2. **Force the answer's shape.** Structured outputs make the reply match a JSON schema (`sds/schema.py`):
   exactly six fields, fixed types, `null` when the sheet doesn't state a value.
3. **Compare with human labels.** Each field has its own match rule (`sds/normalize.py`):
   `UN1234` = `1234`, CAS ignores hyphens, product name allows extra words, melting point within ±1 °C,
   pH within ±0.1.
4. **Report.** Accuracy per field, with every wrong answer saved for error analysis (`run_evaluation.py`).

## Design choices

- **Labelled blind, by a person.** Labels were filled in from the PDFs before looking at any model output.
  An AI-made answer key would make the test circular.
- **One rulebook for model and labeller.** `data/LABELING.md` and the prompt in `sds/extract.py` state the
  same rules, so both sides answer the same question.
- **Suppliers mixed on purpose.** 12 sheets from 6 suppliers (no more than 3 from one), because each
  supplier uses its own layout. Three sheets are for non-hazardous salts, which tests that the model answers
  "None" / `null` instead of inventing a hazard.
- **Tests without an API key.** `extract_fields` takes the client as an argument, so tests use a fake client:
  no network, no cost (`tests/test_extract.py`). 13 tests in total.
- **Failed calls count as wrong.** A sheet the model couldn't process scores zero on every field.
- **Numbers in labels must be numbers.** The scorer refuses `714 °C` instead of guessing, so labelling
  typos stop the run instead of slipping through.

## Limitations and next steps

- **Small, fairly easy test.** 12 sheets, six mostly single-value fields. Next: 50+ sheets including scanned
  and non-English ones, and harder fields (composition tables with several components, exposure limits).
- **One model.** Next: run Claude Sonnet 5.5 on the same set to compare cost against accuracy.
- **No confidence signal.** Next: have the model quote the line it read each value from, so a reviewer can
  check an answer in seconds.

## Run it

```bash
uv venv --python 3.12 --seed && source .venv/bin/activate
uv pip install -r requirements.txt
cp .env.example .env        # then paste your Anthropic API key into .env
python -m pytest            # 13 tests, no API calls
python run_extraction.py --model claude-haiku-5-5
python run_evaluation.py --predictions results/predictions_claude-haiku-5-5.csv
```

**Data:** the PDFs aren't committed (they belong to the suppliers). `data/sources.csv` lists each file's
chemical, supplier and download link. Labels are in `data/labels.csv`; model answers are in `results/`.

Built with the help of an AI coding assistant (Claude). Labels, data collection and review by the author.
