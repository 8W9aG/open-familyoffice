"""Build the event catalogue: one table of S&P 100 events and scheduled macro events (#3729).

Each row is one :class:`Event`. It has a type, a subject, and the times when it happened and
became public. It also has a size where there is one, a source, and whether the time is assumed.
The study
(``scripts/event_study.py``) trades an event only after ``public``. The rows come from:

- the company filings that ``scripts/event_filings_pull.py`` staged, at EDGAR's acceptance time.
- ``sec-insiders``: each day's Form 4 open-market purchases and sales.
- the daily prices: gaps, volume spikes, volatility jumps and breaks from the sector. Each is
  measured against the sessions before it only (:func:`shocks`).
- ``macro-calendar``: the releases, the central banks, the auctions, and the index and expiry
  calendar (:data:`MACRO`).

A company's event counts only while the company is in the S&P 100, as ``index-history`` knew it
when the event became public. The catalogue itself stays private, with the other fetched data:

    uv run python scripts/event_catalogue.py [--store DIR] [--staging DIR]

It writes ``events/catalogue.jsonl`` in the staging folder and prints the count of each type.
"""

from __future__ import annotations

import argparse
import json
import sys
from bisect import bisect_right
from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import asdict, dataclass
from datetime import UTC, date, datetime, time
from pathlib import Path
from typing import Any

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from event_filings_pull import EDGAR, EIGHT_K, FOLDER, INDEX, LATE, STAGING, STAKES  # noqa: E402
from event_study_measures import Panel, hedges, trailing  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.insiders import BUY_VALUE, BUYS, SELL_VALUE, SELLS  # noqa: E402
from open_familyoffice.data.macro.membership import FIELD  # noqa: E402
from open_familyoffice.data.macro.nyse_calendar import ET  # noqa: E402
from open_familyoffice.schedule import DAILY, HOURLY  # noqa: E402
from open_familyoffice.storage.symbol_windows import split, window  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import KNOWN, Store  # noqa: E402
from open_familyoffice.units import Registry, Source  # noqa: E402

STORE = CACHE / "shared"  # the shared local store of scripts/backtest.py
OUT = Path("events") / "catalogue.jsonl"
INSIDERS = "sec-insiders"
MACRO_DATASET = "macro-calendar"
SP100 = "sp100"
EXHIBITS = "9.01"  # an 8-K item that only lists the filing's exhibits
SECOND_CLASS = "GOOG"  # Alphabet's other share class, GOOGL, stands for the company
LATE_FILING, STAKE, STAKE_AMENDED = "late filing", "activist stake", "activist stake, amended"
OFFERING = "share offering"
INSIDER_BUYS, INSIDER_SALES = "insider buys", "insider sales"
GAP_UP, GAP_DOWN = "gap up", "gap down"
VOLUME, VOLATILITY = "volume spike", "volatility jump"
BREAK_UP, BREAK_DOWN = "sector break up", "sector break down"
SIGMAS = 3.0  # the standard deviations that make a gap, a volume spike or a break
TIMES = 3.0  # how many times its mean a day's range must be for a volatility jump
YEAR, QUARTER = 252, 63  # the sessions of each shock's past window
OPEN, CLOSE = time(9, 30), time(16)  # the regular session in New York
DAY = 86400.0  # seconds
PRICES = ("yahoo-finance", "alpha-vantage-prices")  # the daily price datasets
MARKET = "SPY"
SECTORS = ("XLK", "XLF", "XLV", "XLE", "XLI", "XLP", "XLY", "XLU", "XLB", "XLC", "XLRE")


@dataclass(frozen=True)
class Event:
    """One event.

    Attributes:
        type: What happened, such as "8-K 5.02" or "gap up".
        subject: The ticker of the company, or the series of a macro event.
        happened: When it happened, in seconds since 1970 (UTC).
        public: When the outcome became public, in seconds since 1970. It is never earlier
            than ``happened``.
        source: The dataset and symbol, or the filing's accession number.
        assumed: True when the source gives no time of day, and a usual or a latest one is used.
        size: Its size, where it has one: US dollars for insiders, or standard deviations.
    """

    type: str
    subject: str
    happened: float
    public: float
    source: str
    assumed: bool
    size: float | None = None


@dataclass(frozen=True)
class Calendar:
    """One type of macro event: the series it comes from, and what the study trades on it.

    Attributes:
        symbol: The series of ``macro-calendar``.
        instruments: The tickers whose returns the study reads, or none.
        assumed: Whether its time of day is the usual one, not the source's.
        flags: The fields that must be 1 for a bar to count.
        horizon: The bars' horizon, which picks the series' file.
    """

    symbol: str
    instruments: tuple[str, ...] = ()
    assumed: bool = False
    flags: tuple[str, ...] = ()
    horizon: str = DAILY


US = ("SPY", "TLT")
MACRO = {
    "CPI": Calendar("release.10", US, True),
    "Employment Situation": Calendar("release.50", US, True),
    "PPI": Calendar("release.46", US, True),
    "GDP": Calendar("release.53", US, True),
    "retail sales": Calendar("release.9", US, True),
    "FOMC statement": Calendar("fomc.statement", US, False, ("scheduled", "statement")),
    "10-year auction": Calendar("result.note-10y", ("TLT",), False, (), HOURLY),
    "20-year auction": Calendar("result.bond-20y", ("TLT",), False, (), HOURLY),
    "30-year auction": Calendar("result.bond-30y", ("TLT",), False, (), HOURLY),
    "WPSR": Calendar("wpsr.release", ("USO",), True),
    "ECB decision": Calendar("ecb.decision", ("EURUSD",), False, ("scheduled",)),
    "Bank of England decision": Calendar("boe.decision", ("GBPUSD",), False, ("scheduled",)),
    "Bank of Japan decision": Calendar("boj.decision", ("USDJPY",), True, ("scheduled",)),
    "Bank of Canada decision": Calendar("boc.decision", ("USDCAD",), False, ("scheduled",)),
    "RBA decision": Calendar("rba.decision", ("AUDUSD",), False, ("scheduled",)),
    "monthly expiry": Calendar("market.expiry", ("SPY",)),
    "VIX expiry": Calendar("market.vix_expiry", ("SPY",), True),
    "S&P rebalance": Calendar("market.sp_rebalance", ("SPY",)),
    "MSCI review": Calendar("market.msci_review", ("SPY",)),
    "Russell reconstitution": Calendar("market.russell", ("SPY",), False, ("recon",)),
    "period end": Calendar("market.period_end", ("SPY",)),
    "early close": Calendar("market.early_close", ("SPY",)),
    "weekly SPX expiry": Calendar("market.spx_weekly"),
    "natural gas storage": Calendar("ngs.release", (), True),
    "bitcoin halving": Calendar("market.btc_halving"),
    "Deribit expiry": Calendar("market.deribit_expiry"),
}  # in the catalogue, with or without an instrument that the study can trade


def filing_events(rows: Iterable[Mapping[str, Any]], ticker: str, dates: str) -> Iterator[Event]:
    """The events that a company's filings mark, each at its acceptance time.

    Args:
        rows: The company's filings (``event_filings_pull.listed``).
        ticker: Its ticker.
        dates: Its CIK as the registry gives it, with a window of filing dates or without one.

    Yields:
        One event for each item of an 8-K but :data:`EXHIBITS`, and one for each other filing.
    """
    _, first, last = window(dates)
    for row in rows:
        if not first <= row["accepted"][:10] <= last:
            continue
        at = datetime.fromisoformat(row["accepted"]).timestamp()
        if row["form"] == EIGHT_K:
            names = [f"{EIGHT_K} {item}" for item in row["items"] if item != EXHIBITS]
        elif row["form"] in LATE:
            names = [LATE_FILING]
        elif row["form"] in STAKES:
            names = [STAKE_AMENDED if row["form"].endswith("/A") else STAKE]
        else:
            names = [OFFERING]
        for name in names:
            yield Event(name, ticker, at, at, row["accession"], False)


def insider_events(lines: Iterable[Mapping[str, Any]], ticker: str, source: str) -> Iterator[Event]:
    """The days on which a company's insiders reported open-market purchases or sales.

    Args:
        lines: The lines of its ``sec-insiders`` series, first as they were published.
        ticker: Its ticker.
        source: The series, for the row.

    Yields:
        One event for a day with purchases, and one for a day with sales. The SEC's quarterly
        files give the filing date only, so such a day is public at the end of it, UTC.
    """
    seen = set()
    for line in lines:
        if line["time"] in seen:
            continue  # a revision: the first version is the one that was public
        seen.add(line["time"])
        values = line["values"]
        day = datetime.fromisoformat(line["time"]).timestamp()
        known = values[KNOWN]
        for name, shares, worth in ((INSIDER_BUYS, BUYS, BUY_VALUE),
                                    (INSIDER_SALES, SELLS, SELL_VALUE)):  # fmt: skip
            if values[shares] > 0:
                yield Event(name, ticker, day, known, source, known == day + DAY, values[worth])


def moment(day: date, at: time) -> float:
    """A New York time of a day, in seconds since 1970.

    Args:
        day: The day.
        at: The time in New York.

    Returns:
        The moment.
    """
    return datetime.combine(day, at, ET).timestamp()


def shocks(panel: Panel) -> Iterator[Event]:
    """The price and volume shocks of every stock, each against its own past sessions.

    - A gap: the overnight return less the stock's beta times the market's, beyond
      :data:`SIGMAS` standard deviations of its last :data:`YEAR` sessions. It is public at
      the open.
    - A volume spike: the log volume over its last :data:`QUARTER` sessions, in the same way.
    - A volatility jump: the log of high over low, above :data:`TIMES` its mean over the same
      sessions.
    - A break from the sector: the day's return less its hedge, beyond :data:`SIGMAS` times the
      hedge's own residual risk (:func:`event_study_measures.hedges`).

    The last three are public at the close.

    Args:
        panel: The daily prices.

    Yields:
        The events, by type.
    """
    fit = hedges(panel)
    market = panel.market
    overnight = panel.open[1:] / panel.close[:-1] - 1
    overnight = np.vstack([np.full((1, overnight.shape[1]), np.nan), overnight])
    gaps = overnight - fit.alone * overnight[:, [market]]
    with np.errstate(divide="ignore", invalid="ignore"):
        volume = np.where(panel.volume > 0, np.log(panel.volume), np.nan)
        span = np.log(panel.high / panel.low)
    broken = fit.unexplained(panel.returns())
    scores: list[tuple[str, str, np.ndarray, time]] = []
    _, sd = trailing(gaps, YEAR)
    scores.append((GAP_UP, GAP_DOWN, gaps / sd, OPEN))
    mean, sd = trailing(volume, QUARTER)
    scores.append((VOLUME, "", (volume - mean) / sd, CLOSE))
    mean, _ = trailing(span, QUARTER)
    scores.append((VOLATILITY, "", span / mean * SIGMAS / TIMES, CLOSE))
    scores.append((BREAK_UP, BREAK_DOWN, broken / fit.risk, CLOSE))
    for up, down, score, at in scores:
        for t, n in zip(*np.nonzero(np.abs(score) > SIGMAS), strict=True):
            name = up if score[t, n] > 0 else down
            if name and n in panel.stocks:
                when = moment(panel.days[t], at)
                yield Event(name, panel.names[n], when, when, "daily prices", False,
                            round(float(score[t, n]), 3))  # fmt: skip


def macro_events(name: str, kind: Calendar, lines: Iterable[Mapping[str, Any]],
                 now: float) -> Iterator[Event]:  # fmt: skip
    """One type of macro event, at the time its outcome became public.

    A scheduled event's date is known long before it, but its outcome is not. So ``public`` is
    the later of the event's time and the time the series became known.

    Args:
        name: The type.
        kind: Its series, and the flags that a bar needs.
        lines: The series' lines.
        now: The end of the catalogue: a later event hasn't happened.

    Yields:
        The events, each time once.
    """
    latest = {line["time"]: line["values"] for line in lines}
    for when in sorted(latest):
        values = latest[when]
        at = datetime.fromisoformat(when).timestamp()
        if at <= now and all(values.get(flag) == 1 for flag in kind.flags):
            yield Event(name, kind.symbol, at, max(at, values.get(KNOWN, at)),
                        f"{MACRO_DATASET}/{kind.symbol}", kind.assumed)  # fmt: skip


def members(lines: Sequence[Mapping[str, Any]], at: float) -> bool:
    """Whether a symbol was in the index, as known at a time.

    Args:
        lines: Its ``index-history`` lines: the changes of its membership.
        at: The time, in seconds since 1970.

    Returns:
        The state of the last change known by then. False before the first one.
    """
    known = sorted((line["values"][KNOWN], line["values"][FIELD]) for line in lines)
    last = bisect_right([k for k, _ in known], at) - 1
    return last >= 0 and known[last][1] == 1


class Reader:
    """Reads a series from the staged store first, then from the shared one."""

    def __init__(self, stores: Sequence[Store]) -> None:
        """Read from ``stores``, the first that has a series first.

        Args:
            stores: The stores.
        """
        self.stores = stores

    def lines(self, source: Source, horizon: str = DAILY) -> list[dict[str, Any]]:
        """A series' lines.

        Args:
            source: The series.
            horizon: Its bars' horizon.

        Returns:
            The lines of the first store that has the series.

        Raises:
            FileNotFoundError: No store has it. A missing series would otherwise look like a
                type with no events.
        """
        for store in self.stores:
            if (store.root / store.file(source, horizon)).is_file():
                return store.records(source, horizon)
        raise FileNotFoundError(f"no store has {source.dataset}/{source.symbol} ({horizon})")


def tickers(registry: Registry) -> list[str]:
    """The tickers that were in the S&P 100, with one share class for each company.

    Args:
        registry: The registry.

    Returns:
        The tickers, in order.
    """
    return sorted(t for t, unit in registry.tickers.items() if t != SECOND_CLASS
                  and any(s.dataset == INDEX for s in unit.sources))  # fmt: skip


def panel(registry: Registry, reader: Reader, names: Sequence[str], end: str) -> Panel:
    """The daily prices of the stocks, the market and the sector funds, on the market's sessions.

    Args:
        registry: The registry.
        reader: Reads the series.
        names: The stocks.
        end: The last session to read, YYYY-MM-DD. Nothing after it is loaded.

    Returns:
        The panel.
    """
    sources = [registry.tickers[t].sources[0] for t in names]
    sources += [Source("yahoo-finance", t) for t in (MARKET, *SECTORS)]
    bars = []
    for source in sources:
        if source.dataset not in PRICES:
            raise ValueError(f"{source.dataset}/{source.symbol} isn't a daily price series")
        latest = {line["time"][:10]: line["values"] for line in reader.lines(source)}
        bars.append({d: v for d, v in latest.items() if d <= end})
    return Panel.of([*names, MARKET, *SECTORS], bars, MARKET, len(names))


def spaced(events: Iterable[Event], days: Sequence[float], gap: int) -> list[Event]:
    """The events less those too soon after one of the same type and subject.

    Args:
        events: The events.
        days: The sessions' opens, in seconds since 1970, in order.
        gap: The least sessions between the entries of two events that count.

    Returns:
        The events that count, in order of when they became public.
    """
    last: dict[tuple[str, str], int] = {}
    out = []
    for event in sorted(events, key=lambda e: (e.public, e.type, e.subject)):
        entry, key = bisect_right(days, event.public), (event.type, event.subject)
        if key not in last or entry - last[key] >= gap:
            last[key] = entry
            out.append(event)
    return out


def catalogue(registry: Registry, reader: Reader, filings: Path, prices: Panel,
              now: float) -> list[Event]:  # fmt: skip
    """Every event: the companies' while they were members, and the macro events.

    Args:
        registry: The registry.
        reader: Reads the series.
        filings: The folder of the staged filings.
        prices: The daily prices.
        now: The end of the catalogue, in seconds since 1970.

    Returns:
        The events, in order of when they became public.
    """
    found: list[Event] = []
    index: dict[str, list[dict[str, Any]]] = {}
    for ticker in tickers(registry):
        for source in registry.tickers[ticker].sources:
            if source.dataset == INDEX:
                index[ticker] = reader.lines(Source(INDEX, f"{SP100}.{source.symbol}"))
            elif source.dataset == EDGAR:
                path = filings / f"{split(source.symbol)[0]}.jsonl"
                rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]
                found += filing_events(rows, ticker, source.symbol)
            elif source.dataset == INSIDERS:
                name = f"{INSIDERS}/{source.symbol}"
                found += insider_events(reader.lines(source), ticker, name)
    found += shocks(prices)
    kept = [e for e in found if e.public <= now and members(index[e.subject], e.public)]
    for name, kind in MACRO.items():
        lines = reader.lines(Source(MACRO_DATASET, kind.symbol), kind.horizon)
        kept += macro_events(name, kind, lines, now)
    return sorted(kept, key=lambda e: (e.public, e.type, e.subject))


def text(event: Event) -> str:
    """One row of the catalogue's file, with its times in ISO 8601.

    Args:
        event: The event.

    Returns:
        The line.
    """
    row = asdict(event)
    for field in ("happened", "public"):
        row[field] = datetime.fromtimestamp(row[field], UTC).isoformat()
    return json.dumps(row, sort_keys=True) + "\n"


def main(args: Sequence[str] | None = None) -> None:
    """Build the catalogue and write it to the staging folder.

    Args:
        args: The command's arguments, or None for ``sys.argv``.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0] if __doc__ else None)
    parser.add_argument("--store", type=Path, default=STORE)
    parser.add_argument("--staging", type=Path, default=STAGING)
    given = parser.parse_args(args)
    registry, now = units.load(), datetime.now(UTC)
    reader = Reader([Store(given.staging), Store(given.store)])
    prices = panel(registry, reader, tickers(registry), now.date().isoformat())
    events = catalogue(registry, reader, given.staging / FOLDER, prices, now.timestamp())
    (given.staging / OUT).write_text("".join(map(text, events)), encoding="utf-8")
    for name, count in sorted(Counter(e.type for e in events).items()):
        print(f"{count:7,}  {name}")
    print(f"{len(events):7,}  events in {given.staging / OUT}")


if __name__ == "__main__":  # pragma: no cover
    main()
