"""The project's command line, which the deploy workflow runs."""

import importlib
import pkgutil
from pathlib import Path

import click
import pytest
from click.testing import CliRunner
from labinacan.errors import SyncError

from open_familyoffice import cli, commands
from open_familyoffice.cli import main

R2 = ("CF_ACCOUNT_ID", "R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY")


def test_the_command_line_has_the_sites_deploy_and_social_commands():
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "deploy" in result.output and "social" in result.output


def test_a_deploy_with_no_r2_credentials_names_the_missing_ones(tmp_path, monkeypatch):
    for name in R2:
        monkeypatch.delenv(name, raising=False)
    (tmp_path / "index.html").write_text("<p>a page</p>")
    args = ["deploy", "--dist-dir", str(tmp_path), "--bucket", "b", "--dry-run"]
    result = CliRunner().invoke(main, args)
    assert isinstance(result.exception, SyncError)
    assert all(name in str(result.exception) for name in R2)


def test_every_command_module_is_registered_on_main():
    folder = Path(commands.__file__).parent
    disk = tuple(sorted(path.stem for path in folder.glob("*.py") if not path.stem.startswith("_")))
    assert disk
    assert commands.module_names() == disk
    loaded = commands.load()
    assert len(loaded) == len(disk)
    for module_name, loaded_command in zip(disk, loaded, strict=True):
        module = importlib.import_module(f"open_familyoffice.commands.{module_name}")
        assert isinstance(module.command, click.Command)
        assert loaded_command is module.command
        assert module.command.name is not None
        assert module.command.name.replace("-", "_") == module_name
        assert main.commands.get(module.command.name) is module.command


def test_module_names_skips_private_modules_and_sorts(monkeypatch):
    fake = [
        pkgutil.ModuleInfo(None, "zeta", False),  # type: ignore[arg-type]
        pkgutil.ModuleInfo(None, "_helper", False),  # type: ignore[arg-type]
        pkgutil.ModuleInfo(None, "alpha", False),  # type: ignore[arg-type]
    ]
    monkeypatch.setattr(
        pkgutil, "iter_modules", lambda path: fake if path == commands.__path__ else []
    )
    assert commands.module_names() == ("alpha", "zeta")


def test_load_rejects_a_module_whose_command_is_not_a_click_command(monkeypatch):
    bad = type("BadModule", (), {"__name__": "open_familyoffice.commands.bad", "command": "nope"})()
    monkeypatch.setattr(commands, "module_names", lambda: ("bad",))
    monkeypatch.setattr(importlib, "import_module", lambda name: bad)
    with pytest.raises(TypeError, match=r"open_familyoffice\.commands\.bad\.command"):
        commands.load()


def test_cli_getattr_resolves_registered_commands_and_rejects_unknown():
    assert cli.sec_text is main.commands["sec-text"]
    assert cli.evaluate_command is main.commands["evaluate"]
    assert cli.evaluate_portfolio_command is main.commands["evaluate-portfolio"]
    with pytest.raises(AttributeError, match=r"open_familyoffice\.cli.*no_such_command"):
        _ = cli.no_such_command
