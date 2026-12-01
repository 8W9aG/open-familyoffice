"""The project's one Modal app: the hourly tick (``open_familyoffice.tick``).

The tick runs at minute 7 of each hour, UTC. It pulls the data that strategies need,
records it, and lets the strategies and portfolios act in paper trading. At minute 37,
``evaluate_new`` evaluates each strategy whose current version has no evaluation (#876). What it
records stays on the Modal Volume ``open-familyoffice-data``, mounted at ``/data``.

The image installs ``scripts/modal-requirements.txt``: the runtime dependencies exported
from ``uv.lock``, each pinned with its hashes, so pip checks every file. The tick then runs
the same versions that CI tests, and no package resolves afresh in an image that holds the
secret and the Volume. Regenerate the file after a change to ``uv.lock``:

    uv export --frozen --no-default-groups --no-emit-project --format requirements-txt \
        -o scripts/modal-requirements.txt

The image then adds the package and the registry.

The Modal secret ``open-familyoffice`` gives the data sources' keys, ``FRED_API_KEY`` and
``ALPHA_VANTAGE_API_KEY``, and EDGAR's contact, ``SEC_USER_AGENT``. The ``modal`` workflow writes
the secret from the repository's secrets, and deploys this file:

    uv run --frozen --only-group modal modal deploy scripts/modal_app.py
"""

from pathlib import Path

import modal

ROOT = Path(__file__).resolve().parents[1]
DATA = "/data"  # the Volume's mount: the store's root

# Read only when Modal builds the image. Modal imports this file again in the container,
# where the file isn't (ROOT is "/" there), and the image is built by then.
REQUIREMENTS = ROOT / "scripts" / "modal-requirements.txt"

app = modal.App("open-familyoffice")
# The name is store.VOLUME, written out: `modal deploy` may not find the package (a test checks).
volume = modal.Volume.from_name("open-familyoffice-data", create_if_missing=True)
image = (
    modal.Image.debian_slim(python_version="3.12")
    .pip_install_from_requirements(str(REQUIREMENTS), extra_options="--require-hashes")
    .add_local_python_source("open_familyoffice")
    .add_local_dir(str(ROOT / "registry"), remote_path="/root/registry")
    .add_local_file(str(ROOT / "pyproject.toml"), remote_path="/root/pyproject.toml")
)


@app.function(
    image=image,
    volumes={DATA: volume},
    secrets=[modal.Secret.from_name("open-familyoffice")],
    schedule=modal.Cron("7 * * * *"),
    timeout=30 * 60,
)
def tick() -> None:
    """Run one tick on the Volume, then commit what it wrote."""
    from open_familyoffice.tick import main

    main(Path(DATA))
    volume.commit()


@app.function(
    image=image,
    volumes={DATA: volume},
    secrets=[modal.Secret.from_name("open-familyoffice")],
    schedule=modal.Cron("37 * * * *"),
    timeout=60 * 60,
)
def evaluate_new() -> None:
    """Evaluate each strategy whose current version has no evaluation yet, then commit (#876).

    It runs 30 minutes after the tick, so a slow evaluation never delays the tick's paper
    trades. :func:`open_familyoffice.autoeval.run` says which strategies are due, and it
    prints what happened to each one.
    """
    import json
    from datetime import UTC, datetime

    from open_familyoffice import autoeval, units

    volume.reload()  # the tick's pulls, committed since this container started
    report = autoeval.run(units.load(), autoeval.Evaluations(Path(DATA)), datetime.now(UTC))
    print(json.dumps(report, sort_keys=True))
    volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=30 * 60)
def split_hourly_bars(apply: bool = False) -> None:
    """Move the hourly bars that the tick wrote into daily series before #840 (#891).

    Run it by hand, first as a dry run, then with ``--apply``:
    ``modal run scripts/modal_app.py::split_hourly_bars`` prints what each series holds, and
    ``modal run scripts/modal_app.py::split_hourly_bars --apply`` moves the lines.
    It commits the Volume only when it applies.

    Args:
        apply: Whether to move the lines, or only count them.
    """
    import json

    from open_familyoffice import units
    from open_familyoffice.migrations import split_hourly
    from open_familyoffice.store import Store

    print(json.dumps(split_hourly(Store(Path(DATA)), units.load(), apply), sort_keys=True))
    if apply:
        volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=30 * 60)
def import_optionsdx() -> None:
    """Record the optionsDX files waiting in the Volume's inbox, then commit (#240).

    Run it after ``modal volume put``, as ``open_familyoffice.optionsdx`` says.
    """
    from open_familyoffice.optionsdx import INBOX, import_folder
    from open_familyoffice.store import Store

    new, revised = import_folder(Store(Path(DATA)), Path(DATA) / INBOX)
    print(f"{new} new and {revised} revised values")
    volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=60 * 60)
def pull_matches(division: str = "E0", seasons: str = "2425") -> None:
    """Pull football-data.co.uk's match rows into the Volume's store, then commit (#726).

    Run it by hand: ``modal run scripts/modal_app.py::pull_matches --division E0
    --seasons 1213,1314``.

    Args:
        division: The site's division code.
        seasons: The seasons, each four digits, separated by commas.
    """
    from datetime import UTC, datetime

    from open_familyoffice.football import fetch, rows, save

    for season in seasons.split(","):
        found = rows(fetch(division, season), division, season)
        kept = save(Path(DATA), division, found, datetime.now(UTC))
        print(f"{division} {season}: {len(found)} matches, {kept} new or changed")
    volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=6 * 60 * 60)
def pull_filings(ciks: str) -> None:
    """Keep companies' 10-K, 10-Q and S-1 text on the Volume, record its measures, commit (#568).

    Run it by hand: ``modal run scripts/modal_app.py::pull_filings --ciks 320193,789019``.
    A first pull reads every filing of each company, a few hundred megabytes for a large one.

    Args:
        ciks: The companies' central index keys, separated by commas.
    """
    from open_familyoffice.cli import sec_text

    sec_text.callback(tuple(int(c) for c in ciks.split(",")), Path(DATA))  # type: ignore[misc]
    volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=6 * 60 * 60)
def pull_congress_trades(since: int) -> None:
    """Keep the trades that members of Congress disclose on the Volume, then commit it (#814).

    Run it by hand: ``modal run scripts/modal_app.py::pull_congress_trades --since 2025``.
    A later run reads only the reports it hasn't kept.

    Args:
        since: The first year of filings.
    """
    from open_familyoffice.cli import congress_trades

    congress_trades.callback(Path(DATA), since)  # type: ignore[misc]
    volume.commit()


@app.function(
    image=image,
    volumes={DATA: volume},
    secrets=[modal.Secret.from_name("open-familyoffice")],
    timeout=6 * 60 * 60,
)
def pull_spinco_prices() -> None:
    """Keep each spun-off company's Yahoo bars on the Volume, then commit it (#889).

    Run it by hand, after ``sec-edgar/spin-offs`` is on the Volume:
    ``modal run scripts/modal_app.py::pull_spinco_prices``.
    """
    from open_familyoffice.cli import spinco_prices

    spinco_prices.callback(Path(DATA))  # type: ignore[misc]
    volume.commit()


# A build over 200 tickers took 1 hour 41 minutes on one core (#572), so 6 hours leaves room.
@app.function(image=image, volumes={DATA: volume}, timeout=6 * 60 * 60,
              schedule=modal.Cron("0 3 1 * *"))  # fmt: skip
def build_graph() -> None:
    """Build the dependency graph over every ticker, keep it, then commit (#427, #572).

    It runs at 03:00 UTC on the 1st of each month, after the tick has pulled the members.
    Run it by hand with ``modal run scripts/modal_app.py::build_graph``.
    """
    import logging
    from datetime import UTC, datetime

    from open_familyoffice import units
    from open_familyoffice.graphs import LOG_FORMAT, NAME, graph, save
    from open_familyoffice.store import Store

    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)  # the build's progress
    built = save(Store(Path(DATA)), graph(units.load()), datetime.now(UTC))
    usable = sum(e.usable for e in built.edges)
    print(f"{NAME}: {len(built.edges)} edges, {usable} usable, {len(built.skipped)} skipped")
    for line in built.skipped:
        print(f"  skipped {line}")
    volume.commit()


@app.function(image=image, volumes={DATA: volume}, timeout=60 * 60)
def evaluate_strategy(strategy: str, venue: str = "ibkr-us-stocks", regime: str = "uk") -> None:
    """Put a strategy through the harness on the Volume, record it, then commit (#425).

    ``evaluate_new`` evaluates each new or changed strategy with no one running it (#876).
    This function is for a deliberate rerun:
    ``modal run scripts/modal_app.py::evaluate_strategy --strategy pre-fomc-drift``. It does
    what ``open-familyoffice evaluate`` does: it prints the verdict and each check, and it
    records the evaluation in the ledger. Each run is a trial (#7), so run it on purpose.

    Args:
        strategy: The strategy's id.
        venue: The cost model's venue, a key of ``costs.VENUES``.
        regime: The tax regime's code.
    """
    from collections.abc import Callable
    from typing import cast

    from open_familyoffice.cli import evaluate_command

    run = cast("Callable[..., None]", evaluate_command.callback)  # click keeps the function here
    run(strategy, Path(DATA), venue, regime, None)
    volume.commit()
