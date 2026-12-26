"""The comparison rules: what counts as the same answer, field by field."""

from sds.normalize import match


def test_cas_number_ignores_hyphens_and_spaces():
    assert match("cas_number", "554-13-2", " 554132 ")
    assert not match("cas_number", "554-13-2", "1310-73-2")


def test_un_number_with_or_without_prefix():
    assert match("un_number", "UN1823", "1823")


def test_not_regulated_matches_blank():
    # The model says null, the labeller left the cell empty: both mean "no UN number".
    assert match("un_number", None, "")
    assert not match("un_number", None, "1823")


def test_signal_word_is_case_insensitive_and_blank_means_none():
    assert match("signal_word", "Danger", "danger")
    assert match("signal_word", "None", "")
    assert not match("signal_word", "Warning", "Danger")


def test_melting_point_within_one_degree():
    assert match("melting_point_c", 723.4, "723")
    assert not match("melting_point_c", 725, "723")


def test_missing_number_only_matches_missing():
    assert match("melting_point_c", None, "")
    assert not match("melting_point_c", None, "723")


def test_ph_within_a_tenth():
    assert match("ph", 11.65, "11.6")
    assert not match("ph", 11.8, "11.6")


def test_product_name_allows_extra_words():
    assert match("product_name", "Lithium Carbonate, ACS reagent, 99%", "Lithium carbonate")
    assert not match("product_name", "Lithium hydroxide monohydrate", "Lithium carbonate")
