"""Tests for scripts/provider.py and agent_loop.sh --provider."""

# Reads data: scripts/agent_loop.sh, scripts/providers.toml

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
from pathlib import Path

import pytest

from open_familyoffice import draw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "provider.py"
LOOP = ROOT / "scripts" / "agent_loop.sh"

_spec = importlib.util.spec_from_file_location("provider", SCRIPT)
provider = importlib.util.module_from_spec(_spec)
sys.modules["provider"] = provider  # dataclasses look the module up by name
_spec.loader.exec_module(provider)


def test_the_driver_variable_has_one_name():
    assert provider.DRIVER == draw.DRIVER


def test_the_profiles_load_and_name_their_driver():
    known = provider.profiles()
    assert {"anthropic", "deepseek", "zai"} <= set(known)
    deepseek = known["deepseek"]
    assert deepseek.driver == "deepseek/deepseek-flash[1m]"
    assert deepseek.small_model == "deepseek-flash"
    assert deepseek.env["ENABLE_TOOL_SEARCH"] == "false"
    assert known["zai"].key_keychain[-1] == "openinterpretability-zai"
    assert known["anthropic"].driver == "anthropic" and not known["anthropic"].key_required
    assert provider.load("zai").base_url.startswith("https://")
    with pytest.raises(ValueError, match="unknown provider 'nope'"):
        provider.load("nope")


def test_dotenv_value_reads_one_variable(tmp_path):
    env = tmp_path / ".env"
    assert provider.dotenv_value("A", env) is None  # no file
    env.write_text("# c\n\nJUNK\nA=\nexport B = 'two'\nC=\"three\"\n")
    assert provider.dotenv_value("A", env) is None  # empty
    assert provider.dotenv_value("B", env) == "two"
    assert provider.dotenv_value("C", env) == "three"
    assert provider.dotenv_value("D", env) is None


def test_dotenv_paths_add_the_main_checkout(tmp_path):
    assert provider.dotenv_paths(tmp_path) == [tmp_path / ".env"]  # not a git folder
    main = tmp_path / "main"
    main.mkdir()
    subprocess.run(["git", "init", "-q", str(main)], check=True)
    assert provider.dotenv_paths(main) == [main / ".env"]
    sub = main / "sub"
    sub.mkdir()
    assert provider.dotenv_paths(sub) == [sub / ".env", main.resolve() / ".env"]


def test_key_reads_the_environment_then_dotenv_then_the_keychain(tmp_path, monkeypatch):
    p = provider.Provider("x", "m", key_env="X_KEY", key_keychain=("svc-1", "svc-2"))
    env = tmp_path / ".env"
    env.write_text("X_KEY=from-file\n")
    asked: list[str] = []

    def keychain(service: str) -> str | None:
        asked.append(service)
        return "from-keychain" if service == "svc-2" else None

    monkeypatch.setattr(provider, "keychain_value", keychain)
    assert provider.key(p, {"X_KEY": " from-env "}, [env]) == "from-env"
    assert provider.key(p, {"X_KEY": " "}, [tmp_path / "none", env]) == "from-file"
    assert provider.key(p, {}, []) == "from-keychain" and asked == ["svc-1", "svc-2"]
    monkeypatch.setattr(provider, "keychain_value", lambda service: None)
    assert provider.key(p, {}, []) is None
    assert provider.key(provider.Provider("y", "m"), {"X_KEY": "k"}, [env]) is None  # no key_env


def test_keychain_value_reads_security(monkeypatch):
    calls: list[list[str]] = []

    def run(args, **kwargs):
        calls.append(args)
        out = {"has": " secret \n", "empty": "\n"}.get(args[3], "")
        return subprocess.CompletedProcess(args, 0 if out else 44, out, "")

    monkeypatch.setattr(provider.shutil, "which", lambda name: "/usr/bin/security")
    monkeypatch.setattr(provider.subprocess, "run", run)
    assert provider.keychain_value("has") == "secret"
    assert provider.keychain_value("empty") is None
    assert provider.keychain_value("missing") is None
    assert calls[0] == ["security", "find-generic-password", "-s", "has", "-w"]
    monkeypatch.setattr(provider.shutil, "which", lambda name: None)
    assert provider.keychain_value("has") is None


def test_claude_env_points_claude_code_at_the_provider_and_drops_the_anthropic_key():
    base = {"PATH": "/usr/bin", "ANTHROPIC_API_KEY": "sk-ant", "DEEPSEEK_API_KEY": "sk-ds"}
    env = provider.claude_env(provider.load("deepseek"), base, [])
    assert "ANTHROPIC_API_KEY" not in env  # never sent to DeepSeek
    assert env["ANTHROPIC_BASE_URL"] == "https://api.deepseek.com/anthropic"
    assert env["ANTHROPIC_AUTH_TOKEN"] == "sk-ds"
    assert env["ANTHROPIC_MODEL"] == env["ANTHROPIC_DEFAULT_OPUS_MODEL"] == "deepseek-flash[1m]"
    assert env["ANTHROPIC_DEFAULT_SONNET_MODEL"] == "deepseek-flash[1m]"
    assert env["ANTHROPIC_DEFAULT_HAIKU_MODEL"] == "deepseek-flash"
    assert env["CLAUDE_CODE_SUBAGENT_MODEL"] == "deepseek-flash"
    assert env["ENABLE_TOOL_SEARCH"] == "false"
    assert env[provider.DRIVER] == "deepseek/deepseek-flash[1m]"
    assert env["PATH"] == "/usr/bin"  # PRs land as usual: no gh in front of the real one
    assert base["ANTHROPIC_API_KEY"] == "sk-ant"  # the caller's environment is unchanged

    zai = provider.claude_env(provider.load("zai"), {"ZAI_API_KEY": "k"}, [])
    assert zai["CLAUDE_CODE_SUBAGENT_MODEL"] == "glm-5.3-flash[1m]"  # no small model

    assert provider.claude_env(provider.load("anthropic"), base, []) == base


def test_claude_env_says_where_to_put_a_missing_key(monkeypatch):
    monkeypatch.setattr(provider, "keychain_value", lambda service: None)
    where = r"\$ZAI_API_KEY .* keychain entry 'open-familyoffice-zai'"
    with pytest.raises(ValueError, match=where):
        provider.claude_env(provider.load("zai"), {}, [])
    loose = provider.Provider("x", "m", base_url="http://x", key_env="X", key_required=False)
    assert provider.claude_env(loose, {}, [])["ANTHROPIC_AUTH_TOKEN"] == ""
    bare = provider.Provider("x", "m", base_url="http://x", key_env="X")
    with pytest.raises(ValueError, match=r"set \$X \(in the environment or .env\)$"):
        provider.claude_env(bare, {}, [])


def test_main_lists_prints_the_driver_and_refuses_bad_input(monkeypatch, capsys):
    monkeypatch.setattr(provider, "keychain_value", lambda service: None)
    monkeypatch.setattr(provider, "dotenv_paths", lambda: [])
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    monkeypatch.delenv("ZAI_API_KEY", raising=False)
    assert provider.main(["list"]) == 0
    shown = capsys.readouterr().out.splitlines()
    assert any(line.startswith("deepseek") and line.endswith("key found") for line in shown)
    assert any(line.startswith("zai") and line.endswith("key missing") for line in shown)
    assert any(line.startswith("anthropic") and line.endswith("key found") for line in shown)
    assert provider.main(["driver", "zai"]) == 0
    assert capsys.readouterr().out.strip() == "zai/glm-5.3-flash[1m]"
    assert provider.main(["driver", "nope"]) == 2
    assert "unknown provider" in capsys.readouterr().err
    assert provider.main(["exec", "zai", "--", "true"]) == 2  # no key
    assert "no API key for zai" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        provider.main(["exec", "deepseek", "--"])


def test_exec_runs_the_command_with_the_provider_environment(tmp_path):
    env = {**os.environ, "ZAI_API_KEY": "zk", "ANTHROPIC_API_KEY": "sk-ant"}
    shown = subprocess.run(
        [sys.executable, str(SCRIPT), "exec", "zai", "--", "env"],
        cwd=tmp_path, env=env, capture_output=True, text=True, check=True,
    ).stdout.splitlines()  # fmt: skip
    assert "ANTHROPIC_AUTH_TOKEN=zk" in shown
    assert "OFO_DRIVER=zai/glm-5.3-flash[1m]" in shown
    assert not any(line.startswith("ANTHROPIC_API_KEY=") for line in shown)


def test_agent_loop_runs_claude_through_the_provider():
    dry = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--provider", "deepseek", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )  # fmt: skip
    # The project's Python runs provider.py, not the system python3 (#4360).
    python, wrapped = dry.stdout.split(" ", 1)
    assert Path(python).name.startswith("python") and Path(python).is_absolute()
    assert wrapped.startswith(f"{SCRIPT} exec deepseek -- claude -p Run\\ the\\ next-issue\\ ")
    plain = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--provider", "anthropic", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )  # fmt: skip
    assert plain.stdout.startswith("claude -p Run\\ the\\ next-issue\\ skill.")
    bad = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--provider", "nope", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )  # fmt: skip
    assert bad.returncode == 2 and "unknown provider" in bad.stderr
