import pytest
import click


def test_basic_alignment():
    data = {"a": "1", "longkey": "value"}
    result = click.format_key_value_pairs_aligned(data)
    expected = "a      : 1\nlongkey: value"
    assert result == expected


def test_empty_mapping():
    assert click.format_key_value_pairs_aligned({}) == ""


def test_invalid_input():
    with pytest.raises(TypeError):
        click.format_key_value_pairs_aligned([("a", "1")])
