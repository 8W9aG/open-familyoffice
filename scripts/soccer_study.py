"""Run the registered event study of the soccer loss effect, from 2005 (#1912).

#1912 registered the test before any return was read. The events are the wins and losses of
national teams from 2005 (``open_familyoffice/data/markets/cups.py``). The cups are the World
Cup, the UEFA Euro, the Copa América and the AFC Asian Cup. Each event's abnormal return is the
residual of the paper's model 1 on the first trading day after the match. The fit uses the
earlier days only (``scripts/soccer_model.py``). The instruments are the registry's country
funds whose ticker names a ``team``. Each country's main index is a second instrument, where
Yahoo has one (:data:`LOCAL`).
The world return is MSCI World's (:data:`WORLD`).

The prices stay in a scratch store on this machine (:data:`STORE`). Only derived results go
to ``papers/soccer-loss-effect/results.jsonl``:

    uv run python scripts/soccer_study.py
"""

from __future__ import annotations

import json
import sys
from collections.abc import Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

import soccer_model as sm  # noqa: E402

from open_familyoffice import units
from open_familyoffice.data.markets import cups  # noqa: E402
from open_familyoffice.data.markets.fetchers import yahoo  # noqa: E402
from open_familyoffice.store.pullcache import CACHE  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "soccer-loss-effect" / "results.jsonl"
STORE = CACHE / "soccer-study"  # private: Yahoo's terms keep its prices off the site
WORLD = "^990100-USD-STRD"  # MSCI World in US dollars, on Yahoo from 1972
YAHOO = "yahoo-finance"
# Each country's main index on Yahoo, where Yahoo has its history from before 2005 or soon
# after. Eleven countries have none with history, so the study reads only their funds. They
# are Chile, Peru, Qatar, Saudi Arabia, Poland, the UAE, Argentina, Vietnam, Thailand, Kuwait
# and the Philippines.
LOCAL = {
    "Brazil": "^BVSP", "Germany": "^GDAXI", "Spain": "^IBEX", "France": "^FCHI",
    "Japan": "^N225", "England": "^FTSE", "South Korea": "^KS11", "Netherlands": "^AEX",
    "Australia": "^AXJO", "Mexico": "^MXX", "Italy": "FTSEMIB.MI", "Switzerland": "^SSMI",
    "Belgium": "^BFX", "Sweden": "^OMX", "Turkey": "XU100.IS", "Denmark": "^OMXC25",
    "Austria": "^ATX", "China": "000001.SS", "Greece": "GD.AT", "India": "^NSEI",
    "Indonesia": "^JKSE", "Norway": "OSEBX.OL", "Republic of Ireland": "^ISEQ",
    "South Africa": "^J203.JO", "Malaysia": "^KLSE", "Hong Kong": "^HSI",
    "Finland": "^OMXH25", "New Zealand": "^NZ50",
}  # fmt: skip
# The subgroups of the paper's Table II that the study reports, each a test on the events.
GROUPS = {
    "all": lambda _: True,
    "elimination": lambda e: e.elimination,
    "group": lambda e: not e.elimination,
    "world cup": lambda e: e.cup == "FIFA World Cup",
    "continental": lambda e: e.cup != "FIFA World Cup",
}


def closes(store: Store, symbol: str, now: datetime) -> dict[date, float]:
    """A Yahoo series' closes by the market's own date, pulled into the scratch store.

    The close is Yahoo's Adj Close, which adds dividends, where it has one, else its Close.

    Args:
        store: The scratch store.
        symbol: The Yahoo symbol.
        now: The time of the pull.

    Returns:
        The closes.
    """
    source = Source(YAHOO, symbol)
    have = store.bars(source)
    new = yahoo(symbol, "daily", have[-1].time if have else None)
    store.record(source, new, now)
    out = {}
    for bar in store.bars(source):
        value = bar.values.get("Adj Close", bar.values.get("Close"))
        if value is not None and value > 0:
            out[sm.local_day(bar.time)] = value
    return out


def abnormals(prices: dict[date, float], world: dict[date, float],
              found: Sequence[sm.Event]) -> list[tuple[sm.Event, date, float]]:  # fmt: skip
    """Each event's abnormal return on one instrument, from model 1 fitted on earlier days.

    Args:
        prices: The instrument's closes.
        world: The world index's closes.
        found: The events of the instrument's team.

    Returns:
        Each event that has a fit, with its trading day and abnormal return.
    """
    x, y, days = sm.design(sm.series(prices, world))
    if not days:
        return []
    rows = {}
    for event in found:
        i = sm.event_day(days, event.day)
        if i is not None:
            rows[event] = i
    fit = np.ones(len(days), dtype=bool)
    fit[list(rows.values())] = False  # a day with an event is not a day of the model
    out = []
    for event, i in rows.items():
        value = sm.abnormal(x, y, fit, i)
        if value is not None:
            out.append((event, days[i], value))
    return out


def run(now: datetime) -> list[dict[str, object]]:
    """The study's records: the sample, then one test per instrument, result and subgroup.

    Args:
        now: The time of the pulls.

    Returns:
        The records.
    """
    registry = units.load()
    funds = {t.team: t.id for t in registry.tickers.values() if t.team}
    store = Store(STORE)
    matches = cups.matches()
    world = closes(store, WORLD, now)
    records: list[dict[str, object]] = []
    found: dict[str, list[tuple[str, sm.Event, date, float]]] = {"fund": [], "index": []}
    for kind, symbols in (("fund", funds), ("index", LOCAL)):
        for team, symbol in sorted(symbols.items()):
            mine = sm.events(matches, [team])
            for event, day, value in abnormals(closes(store, symbol, now), world, mine):
                found[kind].append((symbol, event, day, value))
                records.append({"kind": "event", "instrument": kind, "symbol": symbol,
                                "team": team, "match": event.day.isoformat(),
                                "day": day.isoformat(), "result": event.result,
                                "elimination": event.elimination, "cup": event.cup,
                                "abnormal": value})  # fmt: skip
    tests: list[dict[str, object]] = []
    trades: dict[str, list[tuple[date, float]]] = {}
    for kind, rows in found.items():
        for result, side in ((sm.LOSS, -1.0), (sm.WIN, 1.0)):
            for name, keep in GROUPS.items():
                picked = [(d, v) for _, e, d, v in rows if e.result == result and keep(e)]
                tests.append({"kind": "test", "instrument": kind, "result": result,
                              "games": name, **sm.summary(picked, side)})  # fmt: skip
    for team, symbol in sorted(funds.items()):  # the strategies' trades, before costs
        sides = [x for e in cups.editions(matches) for x in cups.sides(e) if x.team == team]
        for name, rows in sm.trades(closes(store, symbol, now), sides).items():
            trades.setdefault(name, []).extend(rows)
    for name, rows in sorted(trades.items()):
        spans = (("to 2004", lambda d: d < sm.START), ("from 2005", lambda d: d >= sm.START))
        for span, keep in spans:
            picked = [(d, v) for d, v in rows if keep(d)]
            tests.append({"kind": "trades", "strategy": name, "span": span,
                          **sm.signal(picked)})  # fmt: skip
    sample = {"kind": "sample", "start": sm.START.isoformat(), "now": now.isoformat(),
              "funds": len(funds), "indices": len(LOCAL), "world": WORLD,
              "min_fit": sm.MIN_FIT}  # fmt: skip
    return [sample, *tests, *records]


def main() -> None:
    """Run the study and write its records."""
    found = run(datetime.now(UTC))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r, sort_keys=True) + "\n" for r in found), encoding="utf-8")
    for r in found:
        if r["kind"] in ("test", "trades"):
            print({k: v for k, v in r.items() if k != "kind"})


if __name__ == "__main__":
    main()
