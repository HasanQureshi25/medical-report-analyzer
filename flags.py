"""Deterministic Python checks that compare lab values to reference ranges."""

import re

NUMBER = r"-?\d[\d,]*(?:\.\d+)?"
RANGE_PATTERN = re.compile(rf"^\s*({NUMBER})\s*(?:-|–|—|to)\s*({NUMBER})\s*$", re.IGNORECASE)
BOUND_PATTERN = re.compile(rf"^\s*(<=|>=|≤|≥|<|>)\s*({NUMBER})\s*$")


def parse_number(text: str) -> float | None:
    """Convert a plain numeric string (with optional commas) to a float."""
    cleaned = text.strip().replace(",", "")
    if not re.fullmatch(r"-?\d+(?:\.\d+)?", cleaned):
        return None
    return float(cleaned)


def check_bound(number: float, operator: str, limit: float) -> str:
    """Compare a numeric value against a one-sided reference bound."""
    if operator in ("<=", "≤"):
        return "normal" if number <= limit else "HIGH"
    if operator == "<":
        return "normal" if number < limit else "HIGH"
    if operator in (">=", "≥"):
        return "normal" if number >= limit else "LOW"
    return "normal" if number > limit else "LOW"


def check_range(number: float, low_text: str, high_text: str) -> str:
    """Compare a numeric value against a two-sided reference range."""
    low = parse_number(low_text)
    high = parse_number(high_text)
    if low is None or high is None or low > high:
        return "check manually"
    if number < low:
        return "LOW"
    if number > high:
        return "HIGH"
    return "normal"


def flag(value: str, reference_range: str | None) -> str:
    """Mark a lab value as LOW, HIGH, normal, no range, or check manually."""
    if not reference_range or not reference_range.strip():
        return "no range"
    number = parse_number(str(value))
    if number is None:
        return "check manually"
    range_match = RANGE_PATTERN.fullmatch(reference_range)
    if range_match:
        return check_range(number, range_match.group(1), range_match.group(2))
    bound_match = BOUND_PATTERN.fullmatch(reference_range)
    if bound_match:
        limit = parse_number(bound_match.group(2))
        return "check manually" if limit is None else check_bound(number, bound_match.group(1), limit)
    # Anything complex (e.g. split by sex or age) should be checked by a human.
    return "check manually"
