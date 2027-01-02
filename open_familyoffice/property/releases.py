"""Each month's release of the homes' prices, the rents and the mortgage rate (#4570).

Land Registry, the ONS and the Bank of England publish once a month, and they revise what they
published. So :func:`pull` keeps each release as it was published, under its date, and adds the
bars of the months that are new. ``scripts/modal_app.py`` runs it once a day.

**Where the files are.** ``scripts/property_pull.py`` wrote the first history to
``property/`` under the store's root. Each later release is in
``property/releases/<source>/<date>/``, with a ``note.json`` that says where it came from. The
note is written last, so a folder without one holds a pull that was cut off.

**A bar never changes.** A new fit of the index moves each past level a little. So a new month
takes only its growth from the new fit, and that growth moves on the last bar's level. To see
the index as a later release has it, fit it from the kept releases (:func:`sales`).
"""

# ruff: noqa: S608  # the queries hold only this file's constants and local paths

from __future__ import annotations

import json
import re
import tempfile
from collections.abc import Callable
from datetime import UTC, date, datetime
from email.utils import parsedate_to_datetime
from functools import partial
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Stages

from open_familyoffice import tick
from open_familyoffice.data.markets.fetchers import PARTIAL, Fetcher, FetchSkipped, fred_known
from open_familyoffice.property import files
from open_familyoffice.property.files import HOMES, MORTGAGE, NAMES, RATE, RENTS
from open_familyoffice.property.taxes import Floats, number
from open_familyoffice.schedule import DAILY
from open_familyoffice.storage.pull_holes import stale
from open_familyoffice.store.store import KNOWN, Bar, Store
from open_familyoffice.units import Source

FOLDER = Path("property")  # what scripts/property_pull.py wrote, under the store's root
RELEASES = FOLDER / "releases"
REGISTER, ONS_RENTS, BANK = "land-registry", "ons-rents", "bank-of-england"
CHANGES = f"{files.SALES}pp-monthly-update-new-version.csv"
EDITIONS = (
    "economy/inflationandpriceindices/datasets/priceindexofprivaterentsukmonthlypricestatistics"
)
EDITION = re.compile(r"/(\d{1,2}[a-z]+\d{4})[^/]*$")  # the date in an edition's address
# What scripts/property_pull.py wrote there.
SOLD, COUNTS, PATHS = "sales.parquet", "counts.json", "paths.npz"
PAIRS = "pairs.parquet"  # a temporary file of the fit
LATE = 45  # days: a release comes on the 20th working day of a month, so within about 35 days
LAG = 4  # the months until about all the sales of a month are registered
MEMORY = "8GB"  # the most that a query over all the sales may hold
Get = Callable[[str], Any]


def kept(root: Path, source: str) -> dict[date, dict[str, Any]]:
    """The releases of a source that came whole.

    Args:
        root: The store's root.
        source: The source's folder.

    Returns:
        Each release's note by its date, oldest first.
    """
    notes = sorted((root / RELEASES / source).glob("*/note.json"))
    return {date.fromisoformat(p.parent.name): json.loads(p.read_text()) for p in notes}


def _folder(root: Path, source: str, day: date) -> Path:
    """The folder of a release. It can be there from a pull that was cut off.

    Args:
        root: The store's root.
        source: The source's folder.
        day: The release's date.

    Returns:
        The folder, which exists.
    """
    folder = root / RELEASES / source / day.isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def _note(file: Path, note: dict[str, Any], **more: Any) -> None:
    """Say that a release came whole.

    Args:
        file: The release's file.
        note: Where it came from and when.
        more: What to say beside that.
    """
    text = json.dumps({"file": file.name, **note, **more}, indent=1)
    file.with_name("note.json").write_text(text)


def _last(root: Path, source: Source) -> Bar:
    """The newest bar of a series.

    Args:
        root: The store's root.
        source: The series.

    Returns:
        The bar.

    Raises:
        ValueError: The series has no bar.
    """
    if not (bars := Store(root).bars(source)):
        raise ValueError(f"{source.symbol} has no first history: run scripts/property_pull.py")
    return bars[-1]


def _month(when: str) -> int:
    """The month of a time.

    Args:
        when: The time, ISO 8601.

    Returns:
        The months since January 1995.
    """
    return number(datetime.fromisoformat(when).date())


def _known(day: date) -> float:
    """When a release counts as public: 00:00 UTC on the day after its date.

    Args:
        day: The release's date.

    Returns:
        The time, in seconds since 1970 (UTC).
    """
    return fred_known(day.isoformat())


def _applied(root: Path) -> dict[date, dict[str, Any]]:
    """The kept releases of the register that are newer than ``sales.parquet``.

    Args:
        root: The store's root.

    Returns:
        Each release's note by its date, oldest first.

    Raises:
        ValueError: A month between them has no release.
    """
    base = _month(json.loads((root / FOLDER / COUNTS).read_text())["last"])
    found = {day: note for day, note in kept(root, REGISTER).items() if _month(note["last"]) > base}
    have = {_month(note["last"]) for note in found.values()}
    if missed := set(range(base + 1, max(have, default=base))) - have:
        month = files.first_of(min(missed))
        raise ValueError(f"no release of {month:%B %Y} was kept: run scripts/property_pull.py")
    return found


def sales(root: Path) -> str:
    """The query for every sale, as the newest kept release has them.

    Each release has the sales that it added, changed or deleted. The newest one that names a
    sale decides what the sale is.

    Args:
        root: The store's root.

    Returns:
        The query, with the columns of :data:`files.COLUMNS`.
    """
    base = f"FROM read_parquet('{root / FOLDER / SOLD}')"
    paths = [str(root / RELEASES / REGISTER / day.isoformat() / note["file"])
             for day, note in _applied(root).items()]  # fmt: skip
    if not paths:
        return base
    # A folder's name is its release's date, so the names are in the order of the releases.
    return f"""
        WITH changes AS (
            FROM read_csv({paths}, header = false, quote = '"', columns = {files.COLUMNS},
                          filename = 'release')
            QUALIFY row_number() OVER (PARTITION BY id ORDER BY release DESC) = 1)
        SELECT * {base} ANTI JOIN changes USING (id)
        UNION ALL SELECT * EXCLUDE (release) FROM changes WHERE status <> 'D'
    """


def _fit(root: Path, months: int) -> np.ndarray[Any, np.dtype[np.float64]]:
    """Fit the index again, from the sales of the newest kept release.

    Args:
        root: The store's root.
        months: How many months the index has.

    Returns:
        A row of levels for each of :data:`files.CELLS`, then one for all the homes.
    """
    import duckdb

    stages = Stages(3)
    with tempfile.TemporaryDirectory() as folder, duckdb.connect() as db:
        db.execute(f"SET memory_limit = '{MEMORY}'")
        db.execute(f"SET temp_directory = '{folder}'")
        stages.next("sales")
        files.tables(db, sales(root))
        stages.next("pairs")
        pairs = Path(folder) / PAIRS
        files.pairs(db, pairs, files.last_of(months - 1))
        stages.next("index")
        cells, every = files.indices(db, pairs, months)
    return np.array([fit.levels for fit in (*cells, every)])


def homes(root: Path, now: datetime, get: Get) -> list[Bar]:
    """Keep the register's newest release, and make the bars that it adds.

    Args:
        root: The store's root.
        now: The time of the pull.
        get: How to open a page.

    Returns:
        The new bars of ``UK-HOMES``: none when the release is not new.

    Raises:
        ValueError: The release has no usable sale. It isn't kept, so the next pull reads it again.
            Or the newest release is more than :data:`LATE` days old, so the address may have
            an old copy (#4616).
    """
    import duckdb

    last = _last(root, HOMES)
    with get(CHANGES) as response:
        day = parsedate_to_datetime(response.headers["Last-Modified"]).date()
    if (now.date() - day).days > LATE:
        raise ValueError(f"the register's newest release is of {day}, more than {LATE} days ago: "
                         f"check that {CHANGES} is still the current file")  # fmt: skip
    if day not in kept(root, REGISTER):
        file = _folder(root, REGISTER, day) / "changes.csv"
        note = files.download(CHANGES, file, get)
        with duckdb.connect() as db:
            row = db.execute(
                f"SELECT max(day)[:10] FROM read_csv('{file}', header = false, quote = '\"', "
                f"columns = {files.COLUMNS}) WHERE {files.USABLE} "
                f"AND TRY_CAST(day AS TIMESTAMP)::DATE <= DATE '{day}'"  # no sale is in the future
            ).fetchall()
        if row[0][0] is None:
            raise ValueError(f"the register's release of {day} has no usable sale")
        _note(file, note, last=row[0][0])
    releases = _applied(root)
    if not releases:
        return []
    newest = max(releases)
    first, end = _month(last.time), _month(releases[newest]["last"]) - LAG
    if end <= first:
        return []
    fit = _fit(root, end + 1)
    names = (*NAMES, "value")
    levels = np.array([last.values[name] for name in names])
    out = []
    for month in range(first + 1, end + 1):
        grown = (levels * fit[:, month] / fit[:, first]).tolist()
        values = dict(zip(names, grown, strict=True))  # pragma: no mutate, equivalent: one length
        out.append(files.month_bar(month, _known(newest), values))
    return out


def _editions(get: Get) -> dict[date, str]:
    """The address of each edition of the rents.

    Args:
        get: How to open a page.

    Returns:
        The path of each edition by its date, oldest first. The date is the one in the address,
        because the ONS's own ``releaseDate`` is wrong for some editions.

    Raises:
        ValueError: An address has no date.
    """
    with get(f"{files.ONS}{EDITIONS}/data") as response:
        found = [item["uri"] for item in json.load(response)["datasets"]]
    out = {}
    for path in found:
        if not (match := EDITION.search(path)):
            raise ValueError(f"an edition of the rents has no date: {path}")
        day = datetime.strptime(match[1], "%d%B%Y").date()  # noqa: DTZ007 (a day has no zone)
        out[day] = path
    return dict(sorted(out.items()))


def _gap(levels: Floats, month: int) -> str:
    """What a month of the rents lacks, when it has only some of them.

    Args:
        levels: The rents (:func:`files.rent_levels`).
        month: The month, since January 1995. It can be after the last one.

    Returns:
        A text that names the first missing rent. "" when the month has every rent, or none.
    """
    rows = zip(NAMES, levels, strict=True)  # pragma: no mutate, equivalent: one length
    missing = [name for name, path in rows
               if not np.isfinite(path[month : month + 1]).all()]  # fmt: skip
    if not missing or len(missing) == len(NAMES):
        return ""
    return (f"the rents of {files.first_of(month):%B %Y} lack {len(missing)} of {len(NAMES)}, "
            f"such as {missing[0]}")  # fmt: skip


def rents(root: Path, get: Get) -> list[Bar]:
    """Keep each edition of the rents since the last bar, and make the bars that it adds.

    Args:
        root: The store's root.
        get: How to open a page.

    Returns:
        The new bars of ``UK-RENTS``.

    Raises:
        ValueError: The newest edition's next month lacks some rents. Its bar waits for an edition
            that has them all, because a bar never changes.
        FetchSkipped: The same, after some new bars, which it holds.
    """
    last = _last(root, RENTS)
    month, have, out = _month(last.time), kept(root, ONS_RENTS), []
    gap = ""  # pragma: no mutate, equivalent: only whether it is empty counts
    with np.load(root / FOLDER / PATHS) as paths:
        weights = paths["pairs"] / paths["pairs"].sum()  # as in the first history
    new = {d: p for d, p in _editions(get).items() if _known(d) > last.values[KNOWN]}
    for day, path in new.items():
        file = root / RELEASES / ONS_RENTS / day.isoformat() / "rents.xlsx"
        if day not in have:
            with get(f"{files.ONS}{path}/data") as response:
                name = json.load(response)["downloads"][0]["file"]
            _folder(root, ONS_RENTS, day)
            _note(file, files.download(f"{files.ONS}file?uri={path}/{name}", file, get))
        levels = files.rent_levels(file.read_bytes(), number(day))
        while month + 1 < number(day) and np.isfinite(levels[:, month + 1]).all():
            month += 1
            rents_of = levels[:, month].tolist()
            values = dict(zip(NAMES, rents_of, strict=True))  # pragma: no mutate, equivalent
            mean = float(weights @ levels[:, month])
            out.append(files.month_bar(month, _known(day), {"value": mean, **values}))
        gap = _gap(levels, month + 1)
    if gap and out:
        raise FetchSkipped(f"{PARTIAL}{gap}", out)
    if gap:
        raise ValueError(gap)
    return out


def rate(root: Path, now: datetime, get: Get) -> list[Bar]:
    """Make the bars of the mortgage rate's new months, and keep the file that has them.

    Args:
        root: The store's root.
        now: The time of the pull. The Bank gives no time of a release, so a new month counts
            as public from the first pull that saw it.
        get: How to open a page.

    Returns:
        The new bars of ``UK-MORTGAGE-2Y``.
    """
    with get(files.BANK) as response:
        text = response.read().decode()
    first = _month(_last(root, RATE).time) + 1
    path = files.bank(text, number(now.date()))[MORTGAGE]  # this month has no value yet
    out = [files.month_bar(first + n, now.timestamp(), {"value": float(value)})
           for n, value in enumerate(path[first:]) if np.isfinite(value)]  # fmt: skip
    if out:
        file = _folder(root, BANK, now.date()) / "bank.csv"
        file.write_text(text)
        _note(file, {"url": files.BANK, "pulled": now.isoformat()})
    return out


def pull(root: Path, now: datetime, get: Get = files.opened) -> tuple[dict[str, str], list[str]]:
    """Pull each series that was not pulled yet today, and log it as the tick does.

    Args:
        root: The store's root.
        now: The time of the pull.
        get: How to open a page.

    Returns:
        Each series' status (:func:`tick.pull`), and the series with no passing pull for two
        days (:func:`pull_holes.stale`).
    """
    work = {HOMES: partial(homes, root, now, get), RENTS: partial(rents, root, get),
            RATE: partial(rate, root, now, get)}  # fmt: skip

    def fetcher(make: Callable[[], list[Bar]]) -> Fetcher:
        """Give a pull the arguments of a fetcher. It finds the last bar by itself.

        Args:
            make: The pull.

        Returns:
            The fetcher.
        """
        return lambda *_, **_rooted: make()  # the tick passes a root to the rate's

    store = Store(root)
    fetchers = {source.dataset: fetcher(make) for source, make in work.items()}
    statuses = tick.pull(store, fetchers, {(source, DAILY): DAILY for source in work}, now)
    return statuses, stale(store.pulls(), now, statuses)


def main(root: Path) -> list[str]:
    """Pull what is due now, and print each series' status as JSON.

    Args:
        root: The store's root.

    Returns:
        The series with no passing pull for two days.
    """
    statuses, holes = pull(root, datetime.now(UTC))
    print(json.dumps(statuses, sort_keys=True))
    return holes
