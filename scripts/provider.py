"""Run Claude Code with a model from another provider, such as DeepSeek or Muse.

``scripts/agent_loop.sh --provider <name>`` runs each ``claude -p`` through this script:

    python3 scripts/provider.py exec deepseek -- claude -p /land-experiment ...

The profiles are in ``scripts/providers.toml``. Each provider has an Anthropic-compatible
API, so Claude Code needs only environment variables: the API's address, the key and the
model names. The skills, the tools and ``context: fork`` work as with Claude.

For a provider other than Anthropic, this script also does three things:

- It removes ``ANTHROPIC_API_KEY`` from the environment. Then Claude Code never sends an
  Anthropic key to the other provider.
- It sets ``OFO_DRIVER`` to ``<provider>/<model>``. The draw ledger, the PR body and the
  loop's summary line record it.
- It puts ``scripts/driver_bin`` first on ``PATH``. Its ``gh`` opens each PR as a draft.
  It refuses to merge a PR or to mark it ready, so a person reviews the work first.

The key is read from the environment variable, then from ``.env`` in this folder and in
the main checkout, then from the macOS keychain. It goes only into the environment of the
command that this script runs. Nothing prints it or writes it to a file.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tomllib
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROFILES = ROOT / "scripts" / "providers.toml"
GUARD = ROOT / "scripts" / "driver_bin"  # the gh that keeps each PR a draft
DRIVER = "OFO_DRIVER"  # <provider>/<model>; the same name as open_familyoffice.draw.DRIVER
ANTHROPIC = "anthropic"


@dataclass(frozen=True)
class Provider:
    """One provider's profile from ``scripts/providers.toml``.

    Attributes:
        name: The profile's name, such as "deepseek".
        model: The model that Claude Code drives with. Empty for Claude Code's default.
        base_url: The provider's Anthropic-compatible API. Empty for Anthropic.
        small_model: The model for subagents and quick calls. Empty means ``model``.
        key_env: The environment variable that holds the key.
        key_keychain: The keychain services to read the key from, in order.
        key_required: Whether a run needs the key.
        env: More environment variables for Claude Code.
    """

    name: str
    model: str
    base_url: str = ""
    small_model: str = ""
    key_env: str = ""
    key_keychain: tuple[str, ...] = ()
    key_required: bool = True
    env: Mapping[str, str] = field(default_factory=dict)

    @property
    def driver(self) -> str:
        """``<provider>/<model>``, or the provider's name alone with no model."""
        return f"{self.name}/{self.model}" if self.model else self.name


def profiles(path: Path = PROFILES) -> dict[str, Provider]:
    """Every profile in ``path``, by its name.

    Args:
        path: The TOML file of profiles.

    Returns:
        The profiles.
    """
    found = tomllib.loads(path.read_text(encoding="utf-8"))
    return {
        name: Provider(
            name=name,
            model=str(p.get("model", "")),
            base_url=str(p.get("base_url", "")),
            small_model=str(p.get("small_model", "")),
            key_env=str(p.get("key_env", "")),
            key_keychain=tuple(p.get("key_keychain", ())),
            key_required=bool(p.get("key_required", True)),
            env={k: str(v) for k, v in p.get("env", {}).items()},
        )
        for name, p in found.items()
    }


def load(name: str, path: Path = PROFILES) -> Provider:
    """One profile, by its name.

    Args:
        name: The profile's name.
        path: The TOML file of profiles.

    Returns:
        The profile.

    Raises:
        ValueError: No profile has that name.
    """
    known = profiles(path)
    if name not in known:
        raise ValueError(f"unknown provider {name!r}; known: {', '.join(sorted(known))}")
    return known[name]


def dotenv_paths(cwd: Path | None = None) -> list[Path]:
    """Where to look for ``.env``: this folder, then the main checkout.

    A loop runs in its own worktree, and git ignores ``.env``, so a worktree may have none.

    Args:
        cwd: The folder to look from. None for the current folder.

    Returns:
        The paths in order, each once.
    """
    here = (cwd or Path.cwd()) / ".env"
    done = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, check=False, cwd=cwd,
    )  # fmt: skip
    paths = [here]
    if done.returncode == 0:
        main = Path(done.stdout.strip()).parent / ".env"
        if main.resolve() != here.resolve():
            paths.append(main)
    return paths


def dotenv_value(name: str, path: Path) -> str | None:
    """The value of ``name`` in the ``.env`` file at ``path``, or None.

    Args:
        name: The variable.
        path: The file.

    Returns:
        The value without spaces or quotes at its ends. None when it is empty or missing.
    """
    if not path.is_file():
        return None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        if key.removeprefix("export ").strip() == name and (found := value.strip().strip("\"'")):
            return found
    return None


def keychain_value(service: str) -> str | None:
    """The password of the macOS keychain entry ``service``, or None.

    Args:
        service: The entry's service name.

    Returns:
        The password. None with no entry, or with no ``security`` command.
    """
    if shutil.which("security") is None:
        return None
    done = subprocess.run(
        ["security", "find-generic-password", "-s", service, "-w"],
        capture_output=True, text=True, check=False,
    )  # fmt: skip
    if done.returncode != 0:
        return None
    return done.stdout.strip() or None


def key(provider: Provider, environ: Mapping[str, str], dotenvs: Sequence[Path]) -> str | None:
    """The provider's API key: from the environment, then ``.env``, then the keychain.

    Args:
        provider: The provider.
        environ: The environment.
        dotenvs: The ``.env`` files to read, in order.

    Returns:
        The key, or None when none of them has it.
    """
    if not provider.key_env:
        return None
    if value := environ.get(provider.key_env, "").strip():
        return value
    for path in dotenvs:
        if value := dotenv_value(provider.key_env, path):
            return value
    for service in provider.key_keychain:
        if value := keychain_value(service):
            return value
    return None


def claude_env(
    provider: Provider, environ: Mapping[str, str], dotenvs: Sequence[Path]
) -> dict[str, str]:
    """The environment for Claude Code to drive with ``provider``.

    Args:
        provider: The provider.
        environ: The environment to start from.
        dotenvs: The ``.env`` files to read the key from.

    Returns:
        The new environment. For Anthropic, it is ``environ`` unchanged.

    Raises:
        ValueError: The provider needs a key and has none. The message says where to put it.
    """
    env = dict(environ)
    if provider.name == ANTHROPIC:
        return env
    secret = key(provider, environ, dotenvs)
    if secret is None and provider.key_required:
        where = f"${provider.key_env} (in the environment or .env)"
        if provider.key_keychain:
            where += f" or the keychain entry {provider.key_keychain[0]!r}"
        raise ValueError(f"no API key for {provider.name}: set {where}")
    # Claude Code sends ANTHROPIC_API_KEY to whatever ANTHROPIC_BASE_URL names.
    env.pop("ANTHROPIC_API_KEY", None)
    small = provider.small_model or provider.model
    env |= {
        "ANTHROPIC_BASE_URL": provider.base_url,
        "ANTHROPIC_AUTH_TOKEN": secret or "",
        "ANTHROPIC_MODEL": provider.model,
        "ANTHROPIC_DEFAULT_OPUS_MODEL": provider.model,
        "ANTHROPIC_DEFAULT_SONNET_MODEL": provider.model,
        "ANTHROPIC_DEFAULT_HAIKU_MODEL": small,
        "CLAUDE_CODE_SUBAGENT_MODEL": small,
        DRIVER: provider.driver,
        "PATH": f"{GUARD}{os.pathsep}{env.get('PATH', '')}",
    }
    env |= provider.env
    return env


def main(argv: Sequence[str] | None = None) -> int:
    """List the profiles, print one's driver, or run a command with one.

    Args:
        argv: The arguments. None for ``sys.argv[1:]``.

    Returns:
        The exit status: 0, or 2 for a bad provider or a missing key. ``exec`` doesn't
        return: the command replaces this process.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("list", help="each profile, its driver, and whether its key is found")
    sub.add_parser("driver", help="print <provider>/<model>").add_argument("name")
    run = sub.add_parser("exec", help="run a command with the provider's environment")
    run.add_argument("name")
    run.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    if args.action == "list":
        for p in profiles().values():
            found = p.name == ANTHROPIC or key(p, os.environ, dotenv_paths()) is not None
            print(f"{p.name:10} {p.driver:40} key {'found' if found else 'missing'}")
        return 0
    try:
        provider = load(args.name)
        if args.action == "driver":
            print(provider.driver)
            return 0
        env = claude_env(provider, os.environ, dotenv_paths())
    except ValueError as err:
        print(f"provider: {err}", file=sys.stderr)
        return 2
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        parser.error("exec needs a command after --")
    # The loop's own command, with no shell. It replaces this process.
    os.execvpe(command[0], command, env)  # noqa: S606  # pragma: no cover
    return 0  # pragma: no cover (never reached: execvpe returns only by raising)


if __name__ == "__main__":
    sys.exit(main())
