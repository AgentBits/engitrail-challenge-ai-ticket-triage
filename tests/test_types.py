"""The template's own test: it passes before and after you build triage.py."""

from triage import CATEGORIES, URGENCIES, Prices, Triage


def test_labels_and_defaults():
    assert CATEGORIES == ("billing", "delivery", "account", "other")
    assert URGENCIES == ("low", "normal", "high")
    assert Triage("billing", "high", "Charged twice.").needs_human is False
    assert Prices(1, 5).output_per_mtok == 5
