# Labelling guide

These are the "right answers" the model is graded against, so they must be filled in by a person,
from the PDF itself, **before looking at the model's answers** (otherwise the model's output can bias your labels).

Fill one row per PDF in `data/labels.csv`. Leave a cell **empty** when the sheet doesn't state the value.

| Column | Where on the sheet | Rule |
|---|---|---|
| `file` | | The PDF's file name, exactly, e.g. `lithium_carbonate_fisher_scientific.pdf` |
| `product_name` | Section 1 | As written |
| `cas_number` | Section 1 or 3 | The chemical the product is named after, never water (hydrochloric acid → hydrogen chloride's CAS) |
| `signal_word` | Section 2 | `Danger`, `Warning`, or `None` if there is no signal word ("not a hazardous substance") |
| `un_number` | Section 14 | Digits only (UN1234 → `1234`). If any transport mode (DOT, IMDG, IATA, ADR) gives one, use it. Empty only if all say "not regulated" |
| `melting_point_c` | Section 9 | The number on the melting point (or melting/freezing point) line, in °C, even if it says "decomposes". Range → lower bound. Only °F → convert to °C |
| `ph` | Section 9 | Range → lower bound. Empty if not given or "not applicable" |

For both numbers: `<1` → `1`, `>13` → `13`, `approx. 12` → `12`.

The model gets the same rules in its instructions (`sds/extract.py`), so both sides answer the same question.
