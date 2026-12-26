"""Score the model's answers against the hand-labelled answers."""

from sds.normalize import match
from sds.schema import FIELDS


def score(predictions, labels):
    """Compare every labelled value with the model's answer.

    predictions, labels: dicts of {file name: {field: value}}. A file the model has no answer for
    (for example the API call failed) counts as wrong on every field.
    Returns (rows, summary): rows = one dict per file and field; summary = accuracy per field and overall.
    """
    rows = []
    for file, truth in labels.items():
        answer = predictions.get(file)
        for field in FIELDS:
            predicted = answer.get(field) if answer else None
            correct = answer is not None and match(field, predicted, truth.get(field))
            rows.append({"file": file, "field": field, "predicted": predicted,
                         "labelled": truth.get(field), "correct": correct})

    summary = {}
    for field in FIELDS + ["overall"]:
        chosen = rows if field == "overall" else [r for r in rows if r["field"] == field]
        right = sum(r["correct"] for r in chosen)
        summary[field] = {"correct": right, "total": len(chosen),
                          "accuracy": right / len(chosen) if chosen else None}
    return rows, summary
