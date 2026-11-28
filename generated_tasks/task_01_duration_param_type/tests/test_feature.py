import pytest
import click
from click import DURATION, DurationParamType
from click.exceptions import BadParameter


def test_duration_hours():
    assert DURATION.convert("1h", None, None) == 3600.0


def test_duration_minutes():
    assert DURATION.convert("30m", None, None) == 1800.0


def test_duration_seconds():
    assert DURATION.convert("90s", None, None) == 90.0


def test_duration_milliseconds():
    assert DURATION.convert("500ms", None, None) == 0.5


def test_duration_combined():
    assert DURATION.convert("1h30m", None, None) == 5400.0


def test_duration_full():
    assert DURATION.convert("2h15m30s", None, None) == 8130.0


def test_duration_with_ms():
    assert DURATION.convert("1h30m45s200ms", None, None) == 5445.2


def test_duration_numeric_passthrough():
    assert DURATION.convert(42, None, None) == 42.0
    assert DURATION.convert(3.14, None, None) == 3.14


def test_duration_invalid_string():
    with pytest.raises(BadParameter):
        DURATION.convert("abc", None, None)


def test_duration_empty_string():
    with pytest.raises(BadParameter):
        DURATION.convert("", None, None)


def test_duration_whitespace_only():
    with pytest.raises(BadParameter):
        DURATION.convert("   ", None, None)


def test_duration_no_units():
    with pytest.raises(BadParameter):
        DURATION.convert("123", None, None)


def test_duration_is_param_type():
    assert isinstance(DURATION, DurationParamType)
    assert isinstance(DURATION, click.ParamType)


def test_duration_name():
    assert DURATION.name == "duration"


def test_duration_in_command():
    @click.command()
    @click.option("--timeout", type=DURATION, default=60.0)
    def cli(timeout):
        click.echo(f"{timeout}")

    from click.testing import CliRunner

    runner = CliRunner()
    result = runner.invoke(cli, ["--timeout", "2h"])
    assert result.exit_code == 0
    assert "7200.0" in result.output
