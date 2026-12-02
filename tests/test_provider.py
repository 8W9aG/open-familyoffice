"""Tests for scripts/provider.py, scripts/driver_bin/gh and agent_loop.sh --provider."""

from __future__ import annotations

import importlib.util
import os
import stat
import subprocess
import sys
from pathlib import Path

import pytest

from open_familyoffice import draw

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "provider.py"
GH = ROOT / "scripts" / "driver_bin" / "gh"
LOOP = ROOT / "scripts" / "agent_loop.sh"

_spec = importlib.util.spec_from_file_location("provider", SCRIPT)
provider = importlib.util.module_from_spec(_spec)
sys.modules["provider"] = provider  # dataclasses look the module up by name
_spec.loader.exec_module(provider)


def test_the_driver_variable_has_one_name():
    assert provider.DRIVER == draw.DRIVER


def test_the_profiles_load_and_name_their_driver():
    known = provider.profiles()
    assert {"anthropic", "deepseek", "muse", "zai"} <= set(known)
    deepseek = known["deepseek"]
    assert deepseek.driver == "deepseek/deepseek-flash[1m]"
    assert deepseek.small_model == "deepseek-flash"
    assert deepseek.env["ENABLE_TOOL_SEARCH"] == "false"
    assert known["muse"].key_keychain[-1] == "openinterpretability-muse"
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
    assert env["PATH"] == f"{provider.GUARD}{os.pathsep}/usr/bin"
    assert base["ANTHROPIC_API_KEY"] == "sk-ant"  # the caller's environment is unchanged

    muse = provider.claude_env(provider.load("muse"), {"MUSE_API_KEY": "k"}, [])
    assert muse["CLAUDE_CODE_SUBAGENT_MODEL"] == "muse-spark-1.3-contributor"  # no small model

    assert provider.claude_env(provider.load("anthropic"), base, []) == base


def test_claude_env_says_where_to_put_a_missing_key(monkeypatch):
    monkeypatch.setattr(provider, "keychain_value", lambda service: None)
    where = r"\$MUSE_API_KEY .* keychain entry 'open-familyoffice-muse'"
    with pytest.raises(ValueError, match=where):
        provider.claude_env(provider.load("muse"), {}, [])
    loose = provider.Provider("x", "m", base_url="http://x", key_env="X", key_required=False)
    assert provider.claude_env(loose, {}, [])["ANTHROPIC_AUTH_TOKEN"] == ""
    bare = provider.Provider("x", "m", base_url="http://x", key_env="X")
    with pytest.raises(ValueError, match=r"set \$X \(in the environment or .env\)$"):
        provider.claude_env(bare, {}, [])


def test_main_lists_prints_the_driver_and_refuses_bad_input(monkeypatch, capsys):
    monkeypatch.setattr(provider, "keychain_value", lambda service: None)
    monkeypatch.setattr(provider, "dotenv_paths", lambda: [])
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    monkeypatch.delenv("MUSE_API_KEY", raising=False)
    assert provider.main(["list"]) == 0
    shown = capsys.readouterr().out.splitlines()
    assert any(line.startswith("deepseek") and line.endswith("key found") for line in shown)
    assert any(line.startswith("muse") and line.endswith("key missing") for line in shown)
    assert any(line.startswith("anthropic") and line.endswith("key found") for line in shown)
    assert provider.main(["driver", "muse"]) == 0
    assert capsys.readouterr().out.strip() == "muse/muse-spark-1.3-contributor"
    assert provider.main(["driver", "nope"]) == 2
    assert "unknown provider" in capsys.readouterr().err
    assert provider.main(["exec", "muse", "--", "true"]) == 2  # no key
    assert "no API key for muse" in capsys.readouterr().err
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


def _fake_gh(tmp_path: Path) -> dict[str, str]:
    """A real-looking gh on PATH, after the guard, that prints its arguments."""
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "gh"
    fake.write_text('#!/usr/bin/env bash\necho "real gh: $*"\n', encoding="utf-8")
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    path = f"{GH.parent}{os.pathsep}{bin_dir}{os.pathsep}/usr/bin{os.pathsep}/bin"
    return {**os.environ, "PATH": path, "OFO_DRIVER": "deepseek/x"}


def _gh(env: dict[str, str], *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["gh", *args], env=env, capture_output=True, text=True, check=False)


def test_the_guard_keeps_each_pr_a_draft(tmp_path):
    env = _fake_gh(tmp_path)
    assert _gh(env, "pr", "create", "--title", "t").stdout.strip() == (
        "real gh: pr create --draft --title t"
    )
    assert _gh(env, "pr", "create", "--draft", "-t", "t").stdout.strip() == (
        "real gh: pr create --draft -t t"
    )
    assert _gh(env, "pr", "create", "-d").stdout.strip() == "real gh: pr create -d"
    for args in (("pr", "merge", "5", "--squash"), ("pr", "ready", "5")):
        done = _gh(env, *args)
        assert done.returncode == 3 and done.stdout == ""
        assert "driven by deepseek/x" in done.stderr
    assert _gh(env, "pr", "ready", "5", "--undo").stdout.strip() == "real gh: pr ready 5 --undo"
    assert _gh(env, "pr", "view", "5").stdout.strip() == "real gh: pr view 5"
    assert _gh(env, "issue", "list").stdout.strip() == "real gh: issue list"
    assert _gh(env).stdout.strip() == "real gh:"


def test_the_guard_says_so_when_no_real_gh_exists(tmp_path):
    env = {**os.environ, "PATH": f"{GH.parent}{os.pathsep}/usr/bin{os.pathsep}/bin"}
    if any((Path(d) / "gh").exists() for d in ("/usr/bin", "/bin")):
        pytest.skip("a gh in /usr/bin or /bin")
    done = _gh(env, "pr", "view")
    assert done.returncode == 127 and "no gh found" in done.stderr


def test_agent_loop_runs_claude_through_the_provider():
    dry = subprocess.run(
        [str(LOOP), "next-issue", "--here", "--provider", "deepseek", "--dry-run"],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )  # fmt: skip
    wrapped = f"python3 {SCRIPT} exec deepseek -- claude -p Run\\ the\\ next-issue\\ skill."
    assert dry.stdout.startswith(wrapped)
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


def test_the_guard_passes_shellcheck():
    # `make shell` checks only *.sh files, and the guard must be named gh.
    import shutil

    found = shutil.which("shellcheck")
    if found is None:
        pytest.skip("no shellcheck")
    done = subprocess.run([found, str(GH)], capture_output=True, text=True, check=False)
    assert done.returncode == 0, done.stdout
