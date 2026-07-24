from typer.testing import CliRunner
from contextforge.cli import app

runner = CliRunner()


def test_cli_help():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "Unified AI agent rules manager" in result.stdout


def test_cli_status():
    result = runner.invoke(app, ["status"])
    assert result.exit_code == 0
    assert "Rule Files Status" in result.stdout


def test_cli_audit():
    result = runner.invoke(app, ["audit", "."])
    assert result.exit_code == 0
    assert "Auditing agent rules" in result.stdout
