"""The project's one Modal app and its single function: ``tick`` (#994).

Modal runs :func:`tick` at minute 7 of each hour, UTC. Under ``task="scheduled"``, it pulls
data and lets live units act in paper trading (``open_familyoffice.tick``). A backtest acts at
each bar's start. So an hourly strategy records the backtest's decision for the newest closed
bar (#1235). It then evaluates
new or changed strategies (``open_familyoffice.autoeval``, #876). The dependency graph is
rebuilt locally from the ``next-issue`` loop when a month old (#1512), not on Modal. What it
records stays on the Modal Volume ``open-familyoffice-data``, mounted at ``/data``.

Manual tasks run on the deployed function through ``scripts/modal_task.py`` (#1156).
Never use ``modal run``, which creates a temporary app carrying the hourly cron.
For a new dataset's first pull, pull locally and upload with ``modal volume put``:

    uv run --frozen --only-group modal python scripts/modal_task.py evaluate --arg pre-fomc-drift
    uv run --frozen --only-group modal python scripts/modal_task.py evaluate-new --detach

The image installs ``scripts/modal-requirements.txt``: the runtime dependencies exported
from ``uv.lock``, each pinned with its hashes, so pip checks every file. Regenerate it after
a change to ``uv.lock``:

    uv export --frozen --no-default-groups --no-emit-project --format requirements-txt \
        -o scripts/modal-requirements.txt

The Modal secret ``open-familyoffice`` supplies ``FRED_API_KEY``, ``ALPHA_VANTAGE_API_KEY``,
``SEC_USER_AGENT``, ``DEEPSEEK_API_KEY``, ``ODDS_API_KEY`` (The Odds API, #3252), and
``SQUIGGLE_USER_AGENT`` (Squiggle's contact, #3509). Deploy with:

    uv run --frozen --only-group modal modal deploy scripts/modal_app.py
"""

from __future__ import annotations

from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import cast

import modal

ROOT = Path(__file__).resolve().parents[1]
DATA = "/data"  # the Volume's mount: the store's root
TIMEOUT = 2 * 60 * 60  # the seconds that a run may take
# A lock this old is of a run that was cut off. Modal needs a moment to stop a run.
LONGEST = timedelta(seconds=TIMEOUT, minutes=5)
WAIT = timedelta(minutes=55)  # then the next hour's run waits in its place
TASKS = (
    "scheduled",
    "tick-only",
    "evaluate-new",
    "import-optionsdx",
    "import-aussportsbetting",
    "pull-spinco-prices",
    "pull-gdelt",
    "evaluate",
    "split-hourly",
    "restamp-fx",
    "evaluation-starts",
    "append-revisions",
    "pull-matches",
    "pull-afl",
    "pull-atp",
    "pull-tennis-data",
    "pull-filings",
    "pull-congress",
    "pull-polymarket-wallets",
    "pull-polymarket-wallet-makers",
    "pull-property",
)

# Read only when Modal builds the image. Modal imports this file again in the container,
# where the file isn't (ROOT is "/" there), and the image is built by then.
REQUIREMENTS = ROOT / "scripts" / "modal-requirements.txt"
# The image command that makes certifi's bundle OpenSSL's default CA file (#2604).
CERTIFI = (
    'bundle="$(python -m certifi)" && test -s "$bundle" && ln -sf "$bundle" /usr/lib/ssl/cert.pem'
)

app = modal.App("open-familyoffice")
# The name is store.VOLUME, written out: `modal deploy` may not find the package (a test checks).
volume = modal.Volume.from_name("open-familyoffice-data", create_if_missing=True)
# The lock of the scheduled runs (``storage/run_lock.py``, #3624).
locks = modal.Dict.from_name("open-familyoffice-locks", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install_from_requirements(str(REQUIREMENTS), extra_options="--require-hashes")
    # Debian 12's CA store (2023) has no Sectigo R46 root, which www.treasurydirect.gov uses
    # since 2026. So OpenSSL's default CA file is certifi's current bundle (#2604).
    # /etc/ssl/certs stays trusted too. The build fails if certifi is missing.
    .run_commands(CERTIFI)
    .add_local_python_source("open_familyoffice")
    .add_local_dir(str(ROOT / "registry"), remote_path="/root/registry")
    .add_local_file(str(ROOT / "pyproject.toml"), remote_path="/root/pyproject.toml")
)


def _tick() -> list[str]:
    """Run one hourly tick on the Volume, then commit what it wrote.

    The tick also commits once the live units have acted, before it pulls the other series.
    So a source that hangs until the time limit can't lose their actions (#3616).

    Returns:
        The series with no passing pull for two days (``tick.stale``, #2603).
    """
    from open_familyoffice.tick import main

    report = main(Path(DATA), checkpoint=volume.commit)
    volume.commit()
    return report.stale


def _fail_on(holes: list[str]) -> None:
    """Fail the Modal run when a series has had no passing pull for two days (#2603).

    Args:
        holes: The series' keys (``tick.stale``).

    Raises:
        RuntimeError: ``holes`` isn't empty. The message names at most 10 of them.
    """
    if holes:
        names = ", ".join(holes[:10]) + (", ..." if len(holes) > 10 else "")
        raise RuntimeError(f"{len(holes)} series had no passing pull for two days: {names}")


def _alone(work: Callable[[], None]) -> None:
    """Do a scheduled run's work once no other scheduled run works on the Volume (#3624).

    A run that waits for longer than :data:`WAIT` does nothing. The next run does its work.

    Args:
        work: The run's work.
    """
    import uuid

    from open_familyoffice.storage.run_lock import alone

    # Modal restarts a run that it moved to another machine under the same input id.
    holder = modal.current_input_id() or uuid.uuid4().hex
    with alone(locks, holder, LONGEST, WAIT) as taken:
        if not taken:
            print("another run still works on the Volume: this run does nothing")
            return
        volume.reload()  # what the run before this one committed
        work()


def _run_tick() -> None:
    """Run one hourly tick, and fail when a series has had no passing pull for two days."""
    _fail_on(_tick())


def _evaluate_new() -> None:
    """Evaluate each strategy whose current version has no evaluation yet, then commit (#876)."""
    import json

    from open_familyoffice import autoeval, units

    volume.reload()  # the tick's pulls, committed since this container started
    report = autoeval.run(units.load(), autoeval.Evaluations(Path(DATA)), datetime.now(UTC))
    print(json.dumps(report, sort_keys=True))
    volume.commit()


def _data_path(name: str) -> Path:
    """Resolve a path under :data:`DATA`, refusing paths outside it.

    Args:
        name: The relative path under :data:`DATA`.

    Returns:
        The resolved path inside :data:`DATA`.

    Raises:
        ValueError: ``name`` is empty or resolves outside :data:`DATA`.
    """
    root = Path(DATA).resolve()
    target = (root / name).resolve()
    if not target.is_relative_to(root) or target == root:
        raise ValueError(f"path {name!r} must stay inside {DATA}")
    return target


def _migrate(task: str, name: str, apply: bool) -> None:
    """Correct the Volume's files with one task of :mod:`migrations`, then commit.

    Args:
        task: ``split-hourly`` (#891), ``restamp-fx`` (#933), ``evaluation-starts`` (#2789) or
            ``append-revisions`` (#3962).
        name: The file of ``append-revisions``, from the Volume's root.
        apply: Whether to write, or only count.
    """
    import json

    from open_familyoffice import units
    from open_familyoffice.store import migrations
    from open_familyoffice.store.store import Store

    store = Store(Path(DATA))
    work: dict[str, Callable[[], object]] = {
        "split-hourly": lambda: migrations.split_hourly(store, units.load(), apply),
        "restamp-fx": lambda: migrations.restamp_fx(store, units.load(), apply),
        "evaluation-starts": lambda: migrations.evaluation_starts(store, apply),
        "append-revisions": lambda: migrations.append_revisions(
            store, _data_path(name), datetime.now(UTC), apply
        ),
    }
    print(json.dumps(work[task](), sort_keys=True))
    if apply:
        volume.commit()


def _import_optionsdx() -> None:
    """Record the optionsDX files waiting in the Volume's inbox, then commit (#240)."""
    from open_familyoffice.data.markets.optionsdx import INBOX, import_folder
    from open_familyoffice.store.store import Store

    new, revised = import_folder(Store(Path(DATA)), Path(DATA) / INBOX)
    print(f"{new} new and {revised} revised values")
    volume.commit()


def _import_aussportsbetting() -> None:
    """Keep the prices of the AFL spreadsheet waiting in the Volume's inbox, then commit (#3507)."""
    from open_familyoffice.data.aussportsbetting import FILE, INBOX, import_file

    found, kept, missing = import_file(Path(DATA), Path(DATA) / INBOX / FILE, datetime.now(UTC))
    print(f"{found} matches in the sheet, {kept} rows new or changed")
    for line in missing:
        print(f"no AFL Tables row: {line}")
    volume.commit()


def _pull_matches(spec: str) -> None:
    """Pull football-data.co.uk match rows into the Volume, then commit (#726).

    Args:
        spec: ``<division>:<seasons>`` such as ``E0:2425`` or ``E0:1213,1314``.
    """
    from open_familyoffice.data.markets.football import fetch, rows, save

    division, _, seasons = (spec or "E0:2425").partition(":")
    for season in (seasons or "2425").split(","):
        found = rows(fetch(division, season), division, season)
        kept = save(Path(DATA), division, found, datetime.now(UTC))
        print(f"{division} {season}: {len(found)} matches, {kept} new or changed")
    volume.commit()


def _pull_afl(spec: str) -> None:
    """Pull AFL Tables' match rows into the Volume, then commit (#1504).

    Args:
        spec: A season, such as ``2027``, or a range, such as ``2026-2027``. Empty means this
            year's season. The tick does this by itself while a live strategy holds the AFL
            (``paper_trading.history``, #3977). Otherwise, run it before a backtest.
    """
    from open_familyoffice.data.markets import afl

    for line in afl.pull(Path(DATA), afl.seasons(spec or str(datetime.now(UTC).year))):
        print(line)
    volume.commit()


def _pull_tennis(task: str, spec: str) -> None:
    """Pull ATP matches from ESPN, or their prices from tennis-data.co.uk, then commit (#3930).

    Args:
        task: ``pull-atp``, or ``pull-tennis-data``, which puts prices in the first one's rows.
            Run both weekly from January to November, in this order.
        spec: A season, such as ``2027``, or a range, such as ``2026-2027``. Empty means this
            year's season.
    """
    from open_familyoffice.data import atp, tennis_data
    from open_familyoffice.data.markets import afl

    source = atp if task == "pull-atp" else tennis_data
    for line in source.pull(Path(DATA), afl.seasons(spec or str(datetime.now(UTC).year))):
        print(line)
    volume.commit()


def _pull_filings(
    ciks: str,
    dictionary_url: str | None = None,
    dictionary_version: str | None = None,
) -> None:
    """Keep companies' 10-K, 10-Q and S-1 text on the Volume, then commit (#568, #1147).

    Args:
        ciks: The companies' central index keys, separated by commas.
        dictionary_url: Optional HTTPS URL of the Loughran-McDonald Master Dictionary CSV.
        dictionary_version: Optional version label to record with the dictionary.

    Raises:
        ValueError: ``ciks`` holds no central index key.
    """
    from open_familyoffice.cli import sec_text

    parsed = tuple(int(c) for c in ciks.split(",") if c.strip())
    if not parsed:
        raise ValueError("pull-filings needs at least one CIK in arg")
    run = cast("Callable[..., None]", sec_text.callback)
    run(parsed, Path(DATA), dictionary_url, dictionary_version)
    volume.commit()


def _pull_congress(since: str) -> None:
    """Keep Congress trade disclosures on the Volume, then commit (#814).

    Args:
        since: The first year of filings, such as ``2025``.
    """
    from open_familyoffice.cli import congress_trades

    run = cast("Callable[..., None]", congress_trades.callback)
    run(Path(DATA), int(since))
    volume.commit()


def _pull_spinco_prices() -> None:
    """Keep spun-off companies' Yahoo bars on the Volume, then commit (#889)."""
    from open_familyoffice.cli import spinco_prices

    run = cast("Callable[..., None]", spinco_prices.callback)
    run(Path(DATA))
    volume.commit()


def _pull_gdelt() -> None:
    """Keep the news emotion counts of GDELT's batches since the last run, then commit (#963)."""
    from open_familyoffice.cli import gdelt_command

    run = cast("Callable[..., None]", gdelt_command.callback)
    run(Path(DATA))
    volume.commit()


def _pull_property() -> list[str]:
    """Pull the homes' prices, the rents and the mortgage rate once a day, then commit (#4570).

    Returns:
        The series with no passing pull for two days.
    """
    from open_familyoffice.property import releases

    holes = releases.main(Path(DATA))
    volume.commit()
    return holes


def _pull_polymarket_wallets(symbol: str, makers: bool = False) -> None:
    """Pull one series of the ``polymarket-wallets`` dataset into the Volume, then commit (#3041).

    The task ``pull-polymarket-wallet-makers`` pulls the ``polymarket-wallet-makers`` dataset
    in the same way (#3408).

    The tick pulls every registered prediction-market series. The first pull of this dataset
    reads hundreds of markets, so this task makes it before a ticker reads the series. The
    tick then pulls only the markets that have not settled. The pull runs on Modal because
    Polymarket can't be read from the maintainer's machine.

    Args:
        symbol: The series, such as ``series:btc-up-or-down-daily``.
        makers: True pulls ``polymarket-wallet-makers``, the maker's side of each fill.

    Raises:
        ValueError: ``symbol`` is empty.
        RuntimeError: The pull did not end "ok". The Volume keeps the markets pulled before
            the failure, so a second run reads only the rest.
    """
    import json

    from open_familyoffice.data.markets import polymarket_wallet_makers, polymarket_wallets
    from open_familyoffice.data.markets.fetchers import FETCHERS
    from open_familyoffice.schedule import DAILY
    from open_familyoffice.store.store import Store
    from open_familyoffice.tick import pull
    from open_familyoffice.units import Source

    if not symbol:
        raise ValueError("pull-polymarket-wallets needs a series in arg")
    dataset = polymarket_wallet_makers.DATASET if makers else polymarket_wallets.DATASET
    wanted = {(Source(dataset, symbol), DAILY): DAILY}
    statuses = pull(Store(Path(DATA)), FETCHERS, wanted, datetime.now(UTC))
    print(json.dumps(statuses, sort_keys=True))
    volume.commit()
    failed = {key: status for key, status in statuses.items() if status != "ok"}
    if failed:
        raise RuntimeError(f"the pull failed: {failed}")


def _evaluate(strategy: str, venue: str, regime: str) -> None:
    """Put a strategy through the harness on the Volume, record it, then commit (#425).

    Args:
        strategy: The strategy's id.
        venue: The cost model's venue, a key of ``costs.VENUES``.
        regime: The tax regime's code.
    """
    from open_familyoffice.cli import evaluate_command

    run = cast("Callable[..., None]", evaluate_command.callback)
    run(strategy, Path(DATA), venue, regime, None)
    volume.commit()


def _scheduled() -> None:
    """Run the scheduled work: hourly tick, auto-evaluation, homes (#4570) and GDELT (#1512).

    A series with no passing pull for two days fails the run, after all the work (#2603).
    """
    holes = _tick()
    _evaluate_new()
    holes += _pull_property()
    _pull_gdelt()  # last, so GDELT being down can't stop the rest; it reads 4 batches an hour
    _fail_on(holes)


@app.function(
    image=image,
    volumes={DATA: volume},
    secrets=[modal.Secret.from_name("open-familyoffice")],
    schedule=modal.Cron("7 * * * *"),
    cpu=8.0,
    timeout=TIMEOUT,
    max_containers=1,  # a run that is due while another one works waits in Modal's queue (#3624)
)
def tick(
    task: str = "scheduled",
    arg: str = "",
    venue: str = "ibkr-us-stocks",
    regime: str = "uk",
    apply: bool = False,
    dictionary_url: str | None = None,
    dictionary_version: str | None = None,
) -> None:
    """The project's single Modal entrypoint: runs the hourly schedule or a named task (#994).

    Args:
        task: ``scheduled`` (default), ``tick-only``, ``evaluate-new``, ``evaluate``,
            ``split-hourly``, ``restamp-fx``, ``evaluation-starts``,
            ``append-revisions``, ``import-optionsdx``, ``import-aussportsbetting``,
            ``pull-matches``, ``pull-afl``, ``pull-atp``, ``pull-tennis-data``, ``pull-filings``,
            ``pull-congress``, ``pull-spinco-prices``, ``pull-gdelt``,
            ``pull-polymarket-wallets``, ``pull-polymarket-wallet-makers`` or ``pull-property``.
        arg: Task argument (strategy id, CIKs, year, ``division:seasons``, AFL or ATP seasons such
            as ``2027``, a series, or the file of ``append-revisions``).
        venue: Cost model venue for ``evaluate``.
        regime: Tax regime code for ``evaluate``.
        apply: Apply flag for ``split-hourly``, ``restamp-fx``, ``evaluation-starts`` and
            ``append-revisions``.
        dictionary_url: Optional HTTPS URL of the Loughran-McDonald dictionary for
            ``pull-filings`` (#1147).
        dictionary_version: Optional version label for ``pull-filings`` (#1147).

    Raises:
        ValueError: ``task`` is not a known task name.
    """
    simple: dict[str, Callable[[], None]] = {
        "scheduled": lambda: _alone(_scheduled),
        "tick-only": lambda: _alone(_run_tick),
        "evaluate-new": _evaluate_new,
        "import-optionsdx": _import_optionsdx,
        "import-aussportsbetting": _import_aussportsbetting,
        "pull-spinco-prices": _pull_spinco_prices,
        "pull-gdelt": _pull_gdelt,
        "pull-property": lambda: _alone(lambda: _fail_on(_pull_property())),
    }
    if task in simple:
        simple[task]()
        return
    # Parameterised tasks stay on the same single Modal function so deploys need only one (#994).
    if task == "evaluate":
        _evaluate(arg, venue, regime)
    elif task in ("split-hourly", "restamp-fx", "evaluation-starts", "append-revisions"):
        _alone(lambda: _migrate(task, arg, apply))
    elif task == "pull-matches":
        _pull_matches(arg)
    elif task == "pull-afl":
        _pull_afl(arg)
    elif task in ("pull-atp", "pull-tennis-data"):
        _pull_tennis(task, arg)
    elif task == "pull-filings":
        _pull_filings(arg, dictionary_url, dictionary_version)
    elif task == "pull-congress":
        _pull_congress(arg)
    elif task == "pull-polymarket-wallets":
        _pull_polymarket_wallets(arg)
    elif task == "pull-polymarket-wallet-makers":
        _pull_polymarket_wallets(arg, makers=True)
    else:
        raise ValueError(f"unknown task {task!r}")
