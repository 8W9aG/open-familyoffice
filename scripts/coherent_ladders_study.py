"""Compute the recorded results for the paper on coherent prediction-market boards (#3785).

It asks whether prices made coherent forecast better than the prices as quoted, and whether a
taker can earn the difference. It reads a local cache, ``~/.cache/open-familyoffice/i3785``,
which is never committed:

- ``markets.json`` and ``candles``: the settled Kalshi markets on CPI, payrolls, the Fed and
  GDP, with their hourly bids and asks. ``--pull`` reads what is missing from Kalshi's API.
- ``poly.json``: Polymarket's monthly Bitcoin markets, with their strikes. ``--pull`` reads it.
- The stored trades, nowcasts, Bitcoin bars and football quotes come from the data volume.

It writes ``papers/coherent-strike-ladders/results.jsonl``:

    uv run python scripts/coherent_ladders_study.py [--pull]
    uv run python scripts/paper_figures.py coherent-strike-ladders
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import numpy as np
from labinacan.progress import Progress

sys.path.insert(0, str(Path(__file__).resolve().parent))

import coherent_ladders_boards as cb  # noqa: E402
import coherent_ladders_results as cr  # noqa: E402

from open_familyoffice.data import kalshi_matches  # noqa: E402
from open_familyoffice.data.macro.release_forecasts import FAMILIES  # noqa: E402
from open_familyoffice.data.markets import football, kalshi, web  # noqa: E402
from open_familyoffice.store.store import Bar  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "papers" / "coherent-strike-ladders" / "results.jsonl"
HOME = Path.home() / ".cache" / "open-familyoffice"
CACHE = HOME / "i3785"
STAGED = HOME / "volume-staging/prediction-markets/observations/polymarket"
TESTS = HOME / "backtests"
NOWCAST = TESTS / "kalshi-cpi-nowcast-value/observations/cleveland-fed-nowcast/CPI.jsonl"
GDPNOW = TESTS / "kalshi-gdp-nowcast/observations/fred/GDPNOW.jsonl"
BITCOIN = TESTS / "shared/observations/coinbase-exchange/BTC-USD@hourly.jsonl"
MATCHES = HOME / "kalshi-sports-3719/store"  # football-data's results
EVENTS = "https://gamma-api.polymarket.com/events?series_slug=bitcoin-hit-price-monthly"
PAGE = 50  # events in one page of Polymarket's answer
WINDOW = timedelta(days=45)  # the candles kept before each market's close
PACE = 0.26  # seconds between two requests to Kalshi, below its limit
WORKERS = 6
MONTHLY = 45  # days: a longer Bitcoin event is the year's, not a month's
# The Bureau of Labor Statistics published no October 2025 change of the CPI.
NO_RELEASE = {"KXCPI-25OCT"}
CONDITION = re.compile(r"0x[0-9a-f]{64}")
_LOCK, _NEXT = threading.Lock(), [0.0]


def condition(text: object) -> str:
    """A Polymarket market's condition id, checked, because it becomes a file's name.

    Args:
        text: The id in Polymarket's reply.

    Returns:
        The id.

    Raises:
        ValueError: It isn't "0x" and 64 hexadecimal digits.
    """
    if not isinstance(text, str) or not CONDITION.fullmatch(text):
        raise ValueError(f"not a condition id: {text!r}")
    return text


def _read(url: str, tries: int = 6) -> Any:  # pragma: no cover (network)
    """One of Kalshi's JSON documents, paced across the threads and tried again.

    Args:
        url: The URL.
        tries: The most tries.
    """
    for k in range(tries):
        with _LOCK:
            time.sleep(max(0.0, _NEXT[0] - time.monotonic()))
            _NEXT[0] = time.monotonic() + PACE
        try:
            return kalshi.get(url)
        except urllib.error.HTTPError as error:
            if error.code in (400, 404) or k == tries - 1:
                raise
        except OSError:
            if k == tries - 1:
                raise
        time.sleep(2**k)
    return None


def pull() -> None:  # pragma: no cover (network)
    """Read what the cache lacks: Kalshi's ladders and Polymarket's Bitcoin strikes."""
    folder = CACHE / "candles"
    folder.mkdir(parents=True, exist_ok=True)
    listed = {s: list(kalshi.series_markets(s, _read).values()) for s, *_ in FAMILIES.values()}
    (CACHE / "markets.json").write_text(json.dumps(listed))
    settled = [m for ms in listed.values() for m in ms if m.get("result") in ("yes", "no")]
    bar = Progress("ladders' candles", len(settled))

    def one(record: dict[str, Any]) -> None:
        """Save one market's candles.

        Args:
            record: The market's record.
        """
        path = folder / f"{urllib.parse.quote(record['ticker'], safe='')}.json"
        if not path.is_file():
            end = datetime.fromisoformat(record["close_time"])
            start = max(datetime.fromisoformat(record["open_time"]), end - WINDOW)
            found = kalshi_matches.candles(record | {"open_time": start.isoformat()}, end, _read)
            part = path.with_suffix(".part")
            part.write_text(json.dumps(found))
            part.replace(path)
        bar.step()

    with ThreadPoolExecutor(WORKERS) as pool:
        list(pool.map(one, settled))
    events: list[dict] = []
    while len(events) % PAGE == 0:
        page = web.get_json(f"{EVENTS}&limit={PAGE}&offset={len(events)}")
        if not page:
            break
        events += page
    rows = [{"event": e["id"], "title": e["title"], "start": e["startDate"], "end": e["endDate"],
             "cond": condition(m["conditionId"]), "item": m.get("groupItemTitle") or "",
             "prices": m.get("outcomePrices"), "mstart": m.get("startDate"),
             "closed": m.get("closedTime")} for e in events for m in e["markets"]]  # fmt: skip
    (CACHE / "poly.json").write_text(json.dumps(rows))


def _rows(path: Path) -> list[dict]:  # pragma: no cover (local cache)
    """The rows of a JSON lines file.

    Args:
        path: The file.
    """
    with path.open(encoding="utf-8") as lines:
        return [json.loads(line) for line in lines]


def macro() -> tuple[list[dict], list[dict]]:  # pragma: no cover (local cache)
    """The macro events, and their boards on each day with an anchor where one exists."""
    events = [e for e in cb.ladders(CACHE) if e["event"] not in NO_RELEASE]
    nowcast = [Bar(r["time"], r["values"]) for r in _rows(NOWCAST)]
    gdp = _rows(GDPNOW)
    quarters = [e for e in events if e["family"] == "gdp"]
    out = []
    for e in events:
        for lead in range(cb.SCAN + 1):
            got = cb.board(e, e["end"] - lead * cb.DAY)
            if got is None:
                continue
            anchor = None
            if e["family"] == "cpi":
                anchor = cb.cpi_anchor(e, got, nowcast)
            elif e["family"] == "gdp":
                anchor = cb.gdp_anchor(e, got, lead, quarters, gdp)
            out.append(got | {"lead": lead, "anchor": anchor})
    return events, out


def _yes(path: str) -> tuple[list[float], list[float]]:  # pragma: no cover (local cache)
    """The trades of one stored Polymarket market.

    Args:
        path: The market's condition id.
    """
    return cb.trades(STAGED / f"{path}.jsonl")


def bitcoin() -> list[dict]:  # pragma: no cover (local cache)
    """Both sides of each settled month's Bitcoin ladder, at each lead."""
    listed = json.loads((CACHE / "poly.json").read_text())
    span = {r["event"]: (datetime.fromisoformat(r["start"]).timestamp(),
                         datetime.fromisoformat(r["end"]).timestamp()) for r in listed}  # fmt: skip
    kept = [r for r in listed if span[r["event"]][1] - span[r["event"]][0] < MONTHLY * cb.DAY
            and json.loads(r["prices"] or "[]") in (["1", "0"], ["0", "1"]) and r["closed"]
            and span[r["event"]][1] < time.time() and cb.strike_of(r["item"])]  # fmt: skip
    with ProcessPoolExecutor(WORKERS) as pool:
        found = list(pool.map(_yes, [r["cond"] for r in kept], chunksize=8))
    bars = _rows(BITCOIN)
    hours = {"t": np.array([datetime.fromisoformat(b["time"]).timestamp() for b in bars])}
    hours |= {k.lower(): np.array([b["values"][k] for b in bars]) for k in ("Close", "High", "Low")}
    groups: dict[tuple[str, str], list[dict]] = {}
    for r, t in zip(kept, found, strict=True):
        way, strike = cb.strike_of(r["item"])  # type: ignore[misc]
        groups.setdefault((r["event"], way), []).append(
            {"strike": strike, "paid": int(json.loads(r["prices"])[0]), "trades": t})  # fmt: skip
    out = []
    for (event, way), markets in groups.items():
        start, end = span[event]
        for lead in cb.BTC_LEADS:
            at = end - lead * cb.DAY
            if at <= start + 3600:
                continue
            state = cb.btc_state(hours, start, at, end)
            got = cb.btc_board(event, way, markets, at, end, state)
            if got:
                out.append(got | {"lead": lead, "side": way})
    return sorted(out, key=lambda b: b["at"])


def matches() -> list[dict]:  # pragma: no cover (local cache)
    """Each football match's three quotes at the decision and at kick-off, with its result."""
    out = []
    for division in kalshi_matches.SERIES:
        now = datetime.now().astimezone()
        played = {(r["date"], r["home"], r["away"]): r
                  for r in football.read(MATCHES, division, now)}  # fmt: skip
        for row in _rows(CACHE / "fb/kalshi_matches" / f"{division}.jsonl"):
            game = played.get((row["date"], row["home"], row["away"]))
            if game is None:
                continue
            gap = game["home_goals"] - game["away_goals"]
            paid = [int(gap > 0), int(gap == 0), int(gap < 0)]
            for when, sides in row["quotes"].items():
                three = [sides.get(s) or {} for s in "HDA"]
                bids, asks = ([q.get(k) for q in three] for k in ("bid", "ask"))
                if not all(cr.cm.usable(b, a) for b, a in zip(bids, asks, strict=True)):
                    continue
                mids = [(b + a) / 2 for b, a in zip(bids, asks, strict=True)]
                out.append({"family": "football", "event": row["event"], "when": when,
                            "bids": bids, "asks": asks, "mids": mids, "paid": paid,
                            "end": datetime.fromisoformat(row["kickoff"]).timestamp()})  # fmt: skip
    return out


def main(argv: Sequence[str] | None = None) -> None:  # pragma: no cover (local cache)
    """Pull if asked, run the experiments, and write ``results.jsonl``.

    Args:
        argv: The arguments, or None for the command line's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pull", action="store_true", help="read what the cache lacks")
    if parser.parse_args(argv).pull:
        pull()
    # Every day of the macro ladders is priced once: the scores read some days, the rules all.
    events, boards = macro()
    print(f"{len(events)} macro events, {len(boards)} boards", flush=True)
    btc = bitcoin()
    games = matches()
    print(f"{len(btc)} Bitcoin boards, {len(games)} football boards", flush=True)
    with ProcessPoolExecutor(WORKERS) as pool:
        priced = cr.chances(boards + btc, lambda f, x: pool.map(f, x, chunksize=50))
    daily = [r for r in priced if r["family"] != "btc"]
    boards = [b for b in boards if cr.scored(b)]
    steps: list[Callable[[], list[Mapping]]] = [
        lambda: cr.samples(boards + btc, games),
        lambda: cr.incoherence(boards, btc, games),
        lambda: cr.arbitrage(events),
        lambda: cr.scores(priced),
        lambda: cr.certain(priced) + cr.example(priced),
        lambda: cr.partitions(games),
        lambda: cr.trading(daily),
        lambda: cr.football_trading(games),
    ]
    bar, lines = Progress("experiments", len(steps)), []
    for step in steps:
        lines += step()
        bar.step()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(cr.rounded(line)) + "\n" for line in lines))
    print(f"{len(lines)} results -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":  # pragma: no cover
    main()
