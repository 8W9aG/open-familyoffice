"""The Modal app imports, defines exactly one function, and dispatches every task (#105, #994)."""

# Reads data: .github, open_familyoffice, scripts/modal-requirements.txt, scripts/modal_app.py,
# Reads data: units

import importlib.util
import re
import tomllib
from pathlib import Path

import modal
import pytest
import yaml

from tests.conftest import API_KEYS

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "modal_app.py"
TASK_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "modal_task.py"


class Entries(dict):
    """A ``modal.Dict`` in memory."""

    def put(self, key, value, *, skip_if_exists):
        if skip_if_exists and key in self:
            return False
        self[key] = value
        return True


def _app():
    spec = importlib.util.spec_from_file_location("modal_app", SCRIPT)
    modal_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_app)
    modal_app.locks = Entries()  # no call to Modal
    return modal_app


def _task_runner():
    spec = importlib.util.spec_from_file_location("modal_task", TASK_SCRIPT)
    modal_task = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_task)
    return modal_task


def test_the_modal_app_imports_with_one_function_and_dependencies():
    modal_app = _app()  # no token: Modal looks nothing up until a deploy
    assert modal_app.app.name == "open-familyoffice"
    functions = [v for v in vars(modal_app).values() if isinstance(v, modal.Function)]
    assert functions == [modal_app.tick]
    assert modal_app.REQUIREMENTS.name == "modal-requirements.txt"
    toml = '.add_local_file(str(ROOT / "pyproject.toml"), remote_path="/root/pyproject.toml")'
    assert toml in SCRIPT.read_text()


def test_scheduled_runs_tick_autoeval_and_gdelt_without_graph(monkeypatch):
    """The Modal schedule no longer builds the dependency graph (#1512)."""
    modal_app, calls = _app(), []
    monkeypatch.setattr(modal_app, "_tick", lambda: calls.append("tick") or [])
    monkeypatch.setattr(modal_app, "_evaluate_new", lambda: calls.append("evaluate-new"))
    monkeypatch.setattr(modal_app, "_pull_property", lambda: calls.append("property") or [])
    monkeypatch.setattr(modal_app, "_pull_gdelt", lambda: calls.append("gdelt"))
    modal_app._scheduled()
    assert calls == ["tick", "evaluate-new", "property", "gdelt"]
    assert not hasattr(modal_app, "_build_graph")
    assert "build-graph" not in modal_app.TASKS
    assert "build-graph" not in _task_runner().TASKS
    with pytest.raises(ValueError, match="unknown task"):
        modal_app.tick.local("build-graph")


def test_a_hole_fails_the_scheduled_run_after_all_its_work(monkeypatch):
    """A series with no passing pull for two days fails the run, last (#2603)."""
    modal_app, calls = _app(), []
    holes = [f"sec-insiders/{n}" for n in range(11)]
    monkeypatch.setattr(modal_app, "_tick", lambda: calls.append("tick") or holes)
    monkeypatch.setattr(modal_app, "_evaluate_new", lambda: calls.append("evaluate-new"))
    monkeypatch.setattr(modal_app, "_pull_property", lambda: calls.append("property") or [])
    monkeypatch.setattr(modal_app, "_pull_gdelt", lambda: calls.append("gdelt"))
    monkeypatch.setattr(modal_app.volume, "reload", lambda: None)
    names = ", ".join(holes[:10])
    with pytest.raises(RuntimeError) as error:
        modal_app._scheduled()
    assert str(error.value) == f"11 series had no passing pull for two days: {names}, ..."
    assert calls == ["tick", "evaluate-new", "property", "gdelt"]
    with pytest.raises(RuntimeError) as error:
        modal_app.tick.local("tick-only")
    assert str(error.value).startswith("11 series had no passing pull")
    with pytest.raises(RuntimeError) as error:
        modal_app._fail_on(holes[:10])
    assert str(error.value) == f"10 series had no passing pull for two days: {names}"
    modal_app._fail_on([])  # no hole: no error


def test_the_homes_are_pulled_then_committed_and_a_hole_fails_the_run(monkeypatch):
    """The task and the schedule both pull the releases of the homes (#4570)."""
    from open_familyoffice.property import releases

    modal_app, calls, hole = _app(), [], "ons-private-rents/UK-RENTS"
    monkeypatch.setattr(releases, "main", lambda root: calls.append(str(root)) or [hole])
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    monkeypatch.setattr(modal_app.volume, "reload", lambda: None)
    with pytest.raises(RuntimeError, match=f"1 series had no passing pull for two days: {hole}"):
        modal_app.tick.local("pull-property")
    assert calls == [modal_app.DATA, "commit"]
    monkeypatch.setattr(modal_app, "_tick", list)
    monkeypatch.setattr(modal_app, "_evaluate_new", lambda: None)
    monkeypatch.setattr(modal_app, "_pull_gdelt", lambda: calls.append("gdelt"))
    with pytest.raises(RuntimeError, match=hole):
        modal_app._scheduled()
    assert calls[2:] == [modal_app.DATA, "commit", "gdelt"]


def test_the_tick_returns_its_holes_after_committing(monkeypatch, tmp_path):
    modal_app, calls = _app(), []
    from open_familyoffice import tick

    report = tick.Report(stale=["fred/X"])

    def main(root, checkpoint):  # the live units act, then the tick commits (#3616)
        calls.append(str(root))
        checkpoint()
        return report

    monkeypatch.setattr(tick, "main", main)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    assert modal_app._tick() == ["fred/X"]
    assert calls == [modal_app.DATA, "commit", "commit"]


def test_evaluate_task_runs_the_evaluate_command_on_the_volume_then_commits(monkeypatch):
    from open_familyoffice import cli

    modal_app, calls = _app(), []
    monkeypatch.setattr(cli.evaluate_command, "callback", lambda *a: calls.append(("run", a)))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append(("commit",)))
    modal_app.tick.local("evaluate", "pre-fomc-drift", "free", "nz")
    assert calls == [("run", ("pre-fomc-drift", Path("/data"), "free", "nz", None)), ("commit",)]
    modal_app.tick.local("evaluate", "pre-fomc-drift")
    assert calls[-2] == ("run", ("pre-fomc-drift", Path("/data"), "ibkr-us-stocks", "uk", None))
    with pytest.raises(ValueError, match="unknown task"):
        modal_app.tick.local("bogus")


def test_pull_filings_task_calls_real_sec_text_callback_with_and_without_dictionary(monkeypatch):
    """End-to-end check that ``--task pull-filings`` matches ``cli.sec_text`` (#1147)."""
    from types import SimpleNamespace

    from open_familyoffice import cli
    from open_familyoffice.data.filings import filings, spinoffs, tone

    modal_app = _app()
    pulled: list[tuple[Path, int, object]] = []
    loaded: list[tuple[Path, str, str | None]] = []
    commits: list[str] = []
    fake_dict = SimpleNamespace(version="lm-2024")

    monkeypatch.setattr(spinoffs, "paced", lambda fn: fn)
    monkeypatch.setattr(
        filings,
        "pull",
        lambda store, cik, get, now, dictionary=None: (
            pulled.append((store.root, cik, dictionary)) or (1, 0)
        ),
    )
    monkeypatch.setattr(
        tone,
        "load_dictionary",
        lambda root, *, url, version=None: loaded.append((root, url, version)) or fake_dict,
    )
    monkeypatch.setattr(modal_app.volume, "commit", lambda: commits.append("commit"))

    # Default call without dictionary options passes (None, None) and commits.
    modal_app.tick.local("pull-filings", "320193, 789019")
    assert pulled == [(Path("/data"), 320193, None), (Path("/data"), 789019, None)]
    assert loaded == []
    assert commits == ["commit"]

    # Passing dictionary_url and dictionary_version loads the dictionary and forwards it.
    pulled.clear()
    modal_app.tick.local(
        "pull-filings",
        "320193",
        dictionary_url="https://example.test/lm.csv",
        dictionary_version="2024",
    )
    assert loaded == [(Path("/data"), "https://example.test/lm.csv", "2024")]
    assert pulled == [(Path("/data"), 320193, fake_dict)]
    assert commits == ["commit", "commit"]

    # Direct two-argument sec_text.callback calls also work with its defaults.
    pulled.clear()
    cli.sec_text.callback((320193,), Path("/data"))
    assert pulled == [(Path("/data"), 320193, None)]

    # Empty arg fails cleanly before calling sec_text or committing.
    with pytest.raises(ValueError, match="at least one CIK"):
        modal_app.tick.local("pull-filings", " , ")
    assert len(commits) == 2


def test_the_app_mounts_the_stores_volume():
    """The app writes the Volume's name out, so it must be store.VOLUME (#300)."""
    from open_familyoffice.store.store import VOLUME

    assert f'modal.Volume.from_name("{VOLUME}", create_if_missing=True)' in SCRIPT.read_text()


ROOT = SCRIPT.parents[1]
PIN = re.compile(r"^([A-Za-z0-9_.-]+)==([^\s;\\]+)")


def test_the_image_installs_the_locked_versions_with_their_hashes():
    """The image's requirements are uv.lock's versions, each with a hash (pip checks them).

    So no package resolves afresh in the image that holds the secret and the Volume.
    """
    text = (ROOT / "scripts" / "modal-requirements.txt").read_text(encoding="utf-8")
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    locked = {p["name"]: p.get("version") for p in lock["package"]}
    blocks = [b for b in re.split(r"\n(?=[A-Za-z0-9])", text) if PIN.match(b)]
    pins = {PIN.match(b)[1].lower(): (PIN.match(b)[2], "--hash=sha256:" in b) for b in blocks}
    assert {"labinacan", "yfinance", "statsmodels"} <= set(pins)
    for name, (version, hashed) in pins.items():
        assert hashed, f"{name} has no hash"
        assert locked[name] == version, f"{name}: {version} against {locked[name]} in uv.lock"
    assert (
        'pip_install_from_requirements(str(REQUIREMENTS), extra_options="--require-hashes")'
        in SCRIPT.read_text()
    )


def test_the_image_trusts_certifis_bundle():
    """OpenSSL's default CA file in the image is certifi's bundle, and the build fails without it.

    Debian 12's CA store has no Sectigo R46 root, so TreasuryDirect failed TLS on Modal (#2604).
    """
    modal_app = _app()
    command = modal_app.CERTIFI
    assert '"$(python -m certifi)"' in command
    assert 'test -s "$bundle" && ln -sf "$bundle" /usr/lib/ssl/cert.pem' in command
    text = SCRIPT.read_text()
    assert text.index(".run_commands(CERTIFI)") > text.index(".pip_install_from_requirements(")


def test_one_off_modal_task_runner_has_no_schedule_and_calls_deployed_function(monkeypatch, capsys):
    """One-off tasks invoke the deployed function with no second app or cron (#1156)."""
    from types import SimpleNamespace

    modal_app = _app()
    modal_task = _task_runner()

    # The app keeps exactly one function (the scheduled tick), and modal_task defines none.
    app_fns = [v for v in vars(modal_app).values() if isinstance(v, modal.Function)]
    assert app_fns == [modal_app.tick]
    assert not any(isinstance(v, (modal.App, modal.Function)) for v in vars(modal_task).values())
    assert modal_app.app.name == modal_task.APP
    assert modal_task.FUNCTION == "tick"
    assert modal_task.TASKS == modal_app.TASKS

    # No active script, workflow, or package docstring tells anyone to run `modal run`.
    for rel in (
        "scripts/modal_app.py",
        ".github/workflows/modal.yml",
        "open_familyoffice/data/markets/optionsdx.py",
    ):
        assert "modal run scripts/modal_app.py" not in (ROOT / rel).read_text(encoding="utf-8")

    # Blocking .remote() and detached --detach (.spawn()) both look up the deployed function.
    seen: list[tuple[str, str, str, dict[str, object]]] = []

    class FakeDeployed:
        def __init__(self, app_name: str, fn_name: str):
            self.app_name = app_name
            self.fn_name = fn_name

        def remote(self, **kwargs):
            seen.append(("remote", self.app_name, self.fn_name, kwargs))

        def spawn(self, **kwargs):
            seen.append(("spawn", self.app_name, self.fn_name, kwargs))
            return SimpleNamespace(object_id="fc-123")

    monkeypatch.setattr(modal.Function, "from_name", FakeDeployed)

    modal_task.main(["evaluate", "--arg", "pre-fomc-drift", "--venue", "free", "--regime", "nz"])
    assert seen == [
        (
            "remote",
            "open-familyoffice",
            "tick",
            {
                "task": "evaluate",
                "arg": "pre-fomc-drift",
                "venue": "free",
                "regime": "nz",
                "apply": False,
                "dictionary_url": None,
                "dictionary_version": None,
            },
        )
    ]
    assert capsys.readouterr().out == ""

    modal_task.main(
        [
            "pull-filings",
            "--arg",
            "320193",
            "--dictionary-url",
            "https://example.test/lm.csv",
            "--dictionary-version",
            "2024",
            "--detach",
        ]
    )
    assert seen[-1] == (
        "spawn",
        "open-familyoffice",
        "tick",
        {
            "task": "pull-filings",
            "arg": "320193",
            "venue": "ibkr-us-stocks",
            "regime": "uk",
            "apply": False,
            "dictionary_url": "https://example.test/lm.csv",
            "dictionary_version": "2024",
        },
    )
    assert "spawned open-familyoffice/tick task=pull-filings: fc-123" in capsys.readouterr().out

    with pytest.raises(SystemExit):
        modal_task.main(["bogus"])


def test_the_deploy_writes_every_key_that_the_package_reads():
    """Each deploy replaces the Modal secret, so a key that modal.yml lacks is lost (#2239)."""
    package = "\n".join(
        path.read_text(encoding="utf-8") for path in (ROOT / "open_familyoffice").rglob("*.py")
    )
    read = set(re.findall(r'"([A-Z_]+_(?:API_KEY|USER_AGENT))"', package))
    assert read == set(API_KEYS)

    workflow = yaml.safe_load((ROOT / ".github/workflows/modal.yml").read_text(encoding="utf-8"))
    (step,) = [
        s for s in workflow["jobs"]["deploy"]["steps"] if "secret create" in s.get("run", "")
    ]
    assert set(re.findall(r'"([A-Z_]+)=\$\1"', step["run"])) == read
    assert {k: v for k, v in step["env"].items() if not k.startswith("MODAL_")} == {
        key: f"${{{{ secrets.{key} }}}}" for key in read
    }


def test_pull_polymarket_wallets_pulls_one_series_into_the_volume_then_commits(monkeypatch):
    """The task pulls one series of polymarket-wallets, commits, and fails on a failed pull."""
    from open_familyoffice import tick
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.units import Source

    modal_app, calls = _app(), []
    status = {"key": "ok"}

    def pull(store, fetchers, needed, now):
        calls.append((store.root, fetchers, needed, now.tzinfo is not None))
        return dict(status)

    monkeypatch.setattr(tick, "pull", pull)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("pull-polymarket-wallets", "series:btc-up-or-down-daily")
    wanted = {(Source("polymarket-wallets", "series:btc-up-or-down-daily"), DAILY): DAILY}
    assert calls == [(Path("/data"), FETCHERS, wanted, True), "commit"]

    status["key"] = "error: ConnectError: blocked"
    with pytest.raises(RuntimeError) as error:
        modal_app.tick.local("pull-polymarket-wallets", "series:x")
    assert str(error.value) == "the pull failed: {'key': 'error: ConnectError: blocked'}"
    assert calls[-1] == "commit"  # what it pulled before the failure stays on the Volume

    with pytest.raises(ValueError, match="needs a series"):
        modal_app.tick.local("pull-polymarket-wallets")
    assert len(calls) == 4


def test_pull_polymarket_wallet_makers_pulls_the_maker_rows_of_one_series(monkeypatch):
    """The makers' task pulls its own dataset, as the wallets' task does (#3408)."""
    from open_familyoffice import tick
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.units import Source

    modal_app, wanted = _app(), []
    monkeypatch.setattr(tick, "pull", lambda store, fetchers, needed, now: (
        wanted.append(needed), {"key": "ok"})[1])  # fmt: skip
    monkeypatch.setattr(modal_app.volume, "commit", lambda: None)
    modal_app.tick.local("pull-polymarket-wallet-makers", "tag:fed-rates")
    assert wanted == [{(Source("polymarket-wallet-makers", "tag:fed-rates"), DAILY): DAILY}]
    with pytest.raises(ValueError, match="needs a series"):
        modal_app.tick.local("pull-polymarket-wallet-makers")


def test_pull_afl_pulls_the_given_seasons_or_this_year_into_the_volume_then_commits(monkeypatch):
    """The task pulls AFL Tables' seasons into the Volume, and this year's when given none."""
    from datetime import UTC, datetime

    from open_familyoffice.data.markets import afl

    modal_app, calls = _app(), []
    lines = ["AFL 2025: 1 matches"]
    monkeypatch.setattr(afl, "pull", lambda root, years: calls.append((root, list(years))) or lines)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("pull-afl", "2025-2026")
    before = datetime.now(UTC).year
    modal_app.tick.local("pull-afl", "")
    [this_year] = calls[2][1]
    assert before <= this_year <= datetime.now(UTC).year
    assert calls == [(Path("/data"), [2025, 2026]), "commit",
                     (Path("/data"), [this_year]), "commit"]  # fmt: skip


@pytest.mark.parametrize("task", ["pull-atp", "pull-tennis-data"])
def test_an_atp_task_pulls_the_given_seasons_or_this_year_then_commits(monkeypatch, capsys, task):
    """Each ATP task pulls into the Volume, and this year's season when given none (#3930)."""
    from datetime import UTC, datetime

    from open_familyoffice.data import atp, tennis_data

    modal_app, calls = _app(), []
    module = {"pull-atp": atp, "pull-tennis-data": tennis_data}[task]
    monkeypatch.setattr(
        module, "pull", lambda root, years: calls.append((root, list(years))) or ["a line"]
    )
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local(task, "2025-2026")
    before = datetime.now(UTC).year
    modal_app.tick.local(task, "")
    [this_year] = calls[2][1]
    assert before <= this_year <= datetime.now(UTC).year
    assert calls == [(Path("/data"), [2025, 2026]), "commit",
                     (Path("/data"), [this_year]), "commit"]  # fmt: skip
    assert capsys.readouterr().out == "a line\n" * 2


def test_import_aussportsbetting_keeps_the_inbox_sheet_then_commits(monkeypatch, capsys):
    """The task reads the sheet in the Volume's inbox, prints what it kept, and commits (#3507)."""
    from open_familyoffice.data import aussportsbetting

    modal_app, calls = _app(), []

    def fake(root, path, pulled):
        calls.append((root, path, pulled.tzinfo is not None))
        return 3, 2, ["2010-01-01 Essendon v Melbourne"]

    monkeypatch.setattr(aussportsbetting, "import_file", fake)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local("import-aussportsbetting")
    inbox = Path("/data") / "inbox" / "aussportsbetting" / "afl.xlsx"
    assert calls == [(Path("/data"), inbox, True), "commit"]
    assert capsys.readouterr().out.splitlines() == [
        "3 matches in the sheet, 2 rows new or changed",
        "no AFL Tables row: 2010-01-01 Essendon v Melbourne",
    ]


def test_a_second_scheduled_run_does_no_work_while_the_first_one_runs(monkeypatch, capsys):
    """Two runs on one Volume lose each other's changes, so the second one waits (#3624)."""
    from datetime import timedelta

    from open_familyoffice.storage import run_lock

    modal_app, calls = _app(), []
    monkeypatch.setattr(modal_app.volume, "reload", lambda: calls.append("reload"))
    monkeypatch.setattr(modal_app, "WAIT", timedelta(0))

    def tick():
        calls.append("tick")
        if calls.count("tick") == 1:  # the next hour's run starts while this one works
            modal_app.tick.local()
            modal_app.tick.local("tick-only")
        return []

    monkeypatch.setattr(modal_app, "_tick", tick)
    monkeypatch.setattr(modal_app, "_evaluate_new", lambda: calls.append("evaluate-new"))
    monkeypatch.setattr(modal_app, "_pull_property", lambda: calls.append("property") or [])
    monkeypatch.setattr(modal_app, "_pull_gdelt", lambda: calls.append("gdelt"))
    modal_app.tick.local()
    assert calls == ["reload", "tick", "evaluate-new", "property", "gdelt"]
    assert capsys.readouterr().out.count("this run does nothing") == 2
    assert run_lock.KEY not in modal_app.locks
    modal_app.tick.local("tick-only")  # the lock is free again
    assert calls[5:] == ["reload", "tick"]


def test_modal_queues_a_run_and_the_lock_outlives_the_longest_run():
    modal_app = _app()
    text = SCRIPT.read_text()
    assert "    timeout=TIMEOUT,\n    max_containers=1," in text
    assert modal_app.LONGEST.total_seconds() > modal_app.TIMEOUT
    assert modal_app.WAIT.total_seconds() < 3600  # at most one run waits
    assert 'modal.Dict.from_name("open-familyoffice-locks", create_if_missing=True)' in text


@pytest.mark.parametrize(
    ("task", "name"),
    [("split-hourly", "split_hourly"), ("restamp-fx", "restamp_fx"),
     ("evaluation-starts", "evaluation_starts"), ("append-revisions", "append_revisions")],
)  # fmt: skip
def test_a_correction_holds_the_ticks_lock_and_commits_only_what_it_wrote(
    monkeypatch, capsys, task, name
):
    from open_familyoffice.storage import run_lock
    from open_familyoffice.store import migrations

    modal_app, calls = _app(), []

    def work(store, *args):
        assert run_lock.KEY in modal_app.locks
        calls.append((store.root, args[-1]))
        if task == "append-revisions":
            assert args[0] == Path("/data/corrections/x.jsonl")
        return {"found": 1}

    monkeypatch.setattr(migrations, name, work)
    monkeypatch.setattr(modal_app.volume, "reload", lambda: calls.append("reload"))
    monkeypatch.setattr(modal_app.volume, "commit", lambda: calls.append("commit"))
    modal_app.tick.local(task, "corrections/x.jsonl")
    assert calls == ["reload", (Path("/data"), False)]
    modal_app.tick.local(task, "corrections/x.jsonl", apply=True)
    assert calls[2:] == ["reload", (Path("/data"), True), "commit"]
    assert capsys.readouterr().out == '{"found": 1}\n' * 2


@pytest.mark.parametrize("bad", ["../etc/passwd", "/etc/passwd", "", ".", "a/../../outside"])
def test_append_revisions_refuses_paths_outside_data_folder(monkeypatch, bad):
    from open_familyoffice.store import migrations

    modal_app, called = _app(), []
    monkeypatch.setattr(migrations, "append_revisions", lambda *a: called.append(a))
    monkeypatch.setattr(modal_app.volume, "reload", lambda: None)
    monkeypatch.setattr(modal_app.volume, "commit", lambda: called.append("commit"))
    with pytest.raises(ValueError, match=r"must stay inside /data"):
        modal_app.tick.local("append-revisions", bad, apply=True)
    assert called == []
