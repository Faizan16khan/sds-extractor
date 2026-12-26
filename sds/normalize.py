"""Rules for deciding whether the model's answer matches the hand-labelled answer, field by field.

Exact string matching would be unfair: "UN1823" and "1823" are the same UN number, and a melting point
of 723.0 vs 723.4 is a rounding difference, not an error. Each field gets its own comparison rule.
"""

import re

# How far apart two numbers may be and still count as the same answer.
TOLERANCE = {"melting_point_c": 1.0, "ph": 0.1}


def is_blank(value):
    """None, an empty string or whitespace all mean "the sheet doesn't state this"."""
    return value is None or str(value).strip() == ""


def norm_text(value):
    """Lowercase, keep only letters and digits, collapse spaces: 'Lithium Carbonate, 99%' -> 'lithium carbonate 99'."""
    if is_blank(value):
        return None
    return " ".join(re.sub(r"[^a-z0-9]+", " ", str(value).lower()).split())


def digits_only(value):
    """'554-13-2' -> '554132', 'UN1823' -> '1823'. Blank or no digits -> None."""
    if is_blank(value):
        return None
    digits = re.sub(r"[^0-9]", "", str(value))
    return digits or None


def norm_signal(value):
    """Signal word, case-insensitive. A blank counts as 'none' (no signal word on the sheet)."""
    if is_blank(value):
        return "none"
    return str(value).strip().lower()


def to_number(value):
    """'723' -> 723.0. Blank -> None. Anything that isn't a number raises, so labelling typos get caught."""
    if is_blank(value):
        return None
    return float(value)


def match(field, predicted, labelled):
    """True if the model's answer counts as correct for this field."""
    if field == "product_name":
        p, l = norm_text(predicted), norm_text(labelled)
        if p is None or l is None:
            return p == l
        # Names vary in extras ("Lithium carbonate" vs "Lithium carbonate, ACS reagent"), so one containing the other counts.
        return p == l or p in l or l in p
    if field in ("cas_number", "un_number"):
        return digits_only(predicted) == digits_only(labelled)
    if field == "signal_word":
        return norm_signal(predicted) == norm_signal(labelled)
    if field in TOLERANCE:
        p, l = to_number(predicted), to_number(labelled)
        if p is None or l is None:
            return p == l
        return abs(p - l) <= TOLERANCE[field]
    raise ValueError(f"Unknown field: {field}")
