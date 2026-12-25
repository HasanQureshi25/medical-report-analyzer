"""Tests for deterministic lab value flagging in flags.py."""

from flags import flag


def test_simple_range() -> None:
    """Check LOW, normal, and HIGH for a simple hyphenated range."""
    assert flag("10", "12-16") == "LOW"
    assert flag("14", "12-16") == "normal"
    assert flag("18", "12-16") == "HIGH"


def test_range_boundaries_are_normal() -> None:
    """Check that values equal to the range endpoints count as normal."""
    assert flag("12", "12-16") == "normal"
    assert flag("16", "12-16") == "normal"


def test_range_variants() -> None:
    """Check decimal values, spaces, en-dash, and 'to' separators."""
    assert flag("11.9", "12.0 – 16.0") == "LOW"
    assert flag("13.5", "12 to 16") == "normal"


def test_one_sided_bounds() -> None:
    """Check strict and inclusive one-sided reference limits."""
    assert flag("250", "<200") == "HIGH"
    assert flag("200", "<200") == "HIGH"
    assert flag("200", "<=200") == "normal"
    assert flag("30", ">40") == "LOW"
    assert flag("40", ">40") == "LOW"
    assert flag("40", ">=40") == "normal"


def test_indian_comma_numbers() -> None:
    """Check comma-formatted values and ranges like Indian platelet counts."""
    assert flag("1,50,000", "1,50,000-4,10,000") == "normal"
    assert flag("1,20,000", "1,50,000-4,10,000") == "LOW"
    assert flag("4,50,000", "1,50,000-4,10,000") == "HIGH"


def test_no_range() -> None:
    """Check missing or blank reference ranges."""
    assert flag("14", None) == "no range"
    assert flag("14", "") == "no range"
    assert flag("14", "   ") == "no range"


def test_check_manually() -> None:
    """Check non-numeric results, complex sex-split ranges, and reversed bounds."""
    assert flag("Positive", "Negative") == "check manually"
    assert flag("<0.5", "0-1") == "check manually"
    assert flag("13", "M: 13-17, F: 12-15") == "check manually"
    assert flag("14", "16-12") == "check manually"
