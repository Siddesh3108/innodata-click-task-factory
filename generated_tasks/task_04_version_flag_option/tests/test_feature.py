import click
from click.testing import CliRunner


def test_version_flag_option_prints_version():
    @click.command()
    @click.version_flag_option("1.2.3")
    def cli():
        click.echo("hello")

    runner = CliRunner()
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert result.output.strip() == "1.2.3"


def test_version_flag_option_custom_name():
    @click.command()
    @click.version_flag_option("4.5.6", "--ver")
    def cli():
        click.echo("hello")

    runner = CliRunner()
    result = runner.invoke(cli, ["--ver"])
    assert result.exit_code == 0
    assert result.output.strip() == "4.5.6"


def test_version_flag_option_no_flag_runs_command():
    @click.command()
    @click.version_flag_option("1.0.0")
    def cli():
        click.echo("world")

    runner = CliRunner()
    result = runner.invoke(cli, [])
    assert result.exit_code == 0
    assert result.output.strip() == "world"


def test_version_flag_option_help_text():
    @click.command()
    @click.version_flag_option("1.0.0")
    def cli():
        pass

    runner = CliRunner()
    result = runner.invoke(cli, ["--help"])
    assert "--version" in result.output
    assert "Show the version and exit." in result.output
