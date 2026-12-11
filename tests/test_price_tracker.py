"""Tests for price extraction and CSV history."""

import csv

import pytest

from main import extract_price, record_price


def test_extract_price_from_html_text():
    """HTML tags are stripped before currency amount matching."""
    assert extract_price("<p>Now only <b>$19.95</b></p>") == "$19.95"


def test_missing_price_and_csv_append(tmp_path):
    """Missing prices fail clearly and rows append with a header."""
    with pytest.raises(ValueError, match="No visible"):
        extract_price("<p>Contact us</p>")
    path = tmp_path / "prices.csv"
    record_price(path, "https://example.test/item", "€3.50")
    with path.open(encoding="utf-8", newline="") as source:
        assert list(csv.reader(source))[1][1:] == ["https://example.test/item", "€3.50"]
