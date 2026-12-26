"""Scoring: accuracy per field, and failed extractions counted as wrong."""

from sds.evaluate import score

LABELS = {
    "a.pdf": {"product_name": "Lithium carbonate", "cas_number": "554-13-2", "signal_word": "Warning",
              "un_number": "", "melting_point_c": "723", "ph": "11.6"},
    "b.pdf": {"product_name": "Sodium hydroxide", "cas_number": "1310-73-2", "signal_word": "Danger",
              "un_number": "1823", "melting_point_c": "318", "ph": "14"},
}


def test_all_correct_gives_100_percent():
    rows, summary = score(LABELS, LABELS)
    assert summary["overall"] == {"correct": 12, "total": 12, "accuracy": 1.0}


def test_one_wrong_field_is_counted_once():
    predictions = {"a.pdf": dict(LABELS["a.pdf"]), "b.pdf": dict(LABELS["b.pdf"], ph="12")}
    rows, summary = score(predictions, LABELS)
    assert summary["ph"]["correct"] == 1 and summary["ph"]["total"] == 2
    assert summary["overall"]["correct"] == 11


def test_missing_prediction_is_wrong_on_every_field():
    rows, summary = score({"a.pdf": LABELS["a.pdf"]}, LABELS)
    wrong = [r for r in rows if not r["correct"]]
    assert len(wrong) == 6 and all(r["file"] == "b.pdf" for r in wrong)
    assert summary["overall"]["accuracy"] == 0.5
