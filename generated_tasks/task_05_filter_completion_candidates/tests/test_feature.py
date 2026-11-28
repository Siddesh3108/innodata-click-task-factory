import pytest
import click
from click.shell_completion import filter_completion_candidates


def test_filter_basic_match():
    candidates = ["start", "stop", "status", "restart"]
    assert filter_completion_candidates(candidates, "st") == ["start", "stop", "status"]


def test_filter_case_insensitive():
    candidates = ["Alpha", "beta", "Gamma"]
    assert filter_completion_candidates(candidates, "a") == ["Alpha"]
    assert filter_completion_candidates(candidates, "B") == ["beta"]
    assert filter_completion_candidates(candidates, "g") == ["Gamma"]


def test_filter_empty_incomplete_returns_all():
    candidates = ["one", "two", "three"]
    assert filter_completion_candidates(candidates, "") == candidates


def test_filter_invalid_candidates_type():
    with pytest.raises(TypeError):
        filter_completion_candidates("not-a-list", "a")


def test_filter_invalid_element_type():
    with pytest.raises(TypeError):
        filter_completion_candidates(["valid", 123], "v")


def test_filter_invalid_incomplete_type():
    with pytest.raises(TypeError):
        filter_completion_candidates(["a", "b"], None)
