"""Choose the ``small-banks`` basket and write its tickers, with no later return (#4954).

The candidates are the stocks of ``scripts/event_wide_pull.py``'s listing, delisted ones included.
A bank is a stock whose name matches one company that EDGAR lists under a bank's SIC code
(:data:`CODES`). It is small when its mean traded value a day was under :data:`MOST` over its
first :data:`MONTHS` months from :data:`START`. So no later size and no return chooses a member.

With ``--store``, a member must also have an earnings 8-K at the SEC while its stock traded, and
a quarterly EPS. A company with neither can give no signal, or it is an older company of the same
name. So pull the members' series first, and then run the script again with the store.

A new ticker takes its spread from the SEC's file of 2013 when the file has its symbol. A ticker
that is in the registry already keeps its spread, so no other strategy's record goes stale.

    uv run python scripts/small_banks.py <the SEC's ZIP of 2013 spreads> [--store DIR]

It needs ``SEC_USER_AGENT`` for the lists of companies, which it keeps in the staging folder.
"""

from __future__ import annotations

import argparse
import csv
import html
import io
import json
import re
import sys
from collections.abc import Iterable, Mapping, Sequence
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

from event_filings_pull import limited  # noqa: E402
from event_wide_pull import CIKS, ROOT  # noqa: E402
from sp100_spreads import CHECKED, SEC_PAGE, SINCE, medians  # noqa: E402

from open_familyoffice import units  # noqa: E402
from open_familyoffice.data.filings.earnings import EPS_FIELD, RELEASE_ITEM  # noqa: E402
from open_familyoffice.data.filings.spinoffs import GAP, Get, retried  # noqa: E402
from open_familyoffice.data.markets import fetchers  # noqa: E402
from open_familyoffice.store.store import Store  # noqa: E402
from open_familyoffice.units import Source  # noqa: E402

CODES = ("6021", "6022", "6035", "6036")  # national and state banks, and savings institutions
LIST = ("https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&SIC={code}&type=10-K"
        "&owner=include&count={count}&start={start}&output=atom")  # fmt: skip
MAX_PAGES = 100
PAGE = 100  # the most companies on one page of EDGAR's list
ENTRY = re.compile(r"<entry>.*?</entry>", re.S)
COMPANY = re.compile(r"<cik>(\d+)</cik>.*?<name>([^<]*)</name>", re.S)
# A foreign country's code has a digit, such as M0 for Japan. Some US companies have no code.
FOREIGN = re.compile(r"<state>(?:\d\w|\w\d)</state>\s*</company-info>")
START = "2013-01"  # the first month that counts
MONTHS = 12  # the months that decide whether a bank is small
QUOTED = "2013-12"  # a stock with no price by then isn't the SEC file's company
SESSIONS = 21  # sessions in a month
MOST = 10e6  # a small bank's mean traded value a day is under this, in USD
# The idea came from MVBF's fall (docs/tickers/MVBF.md). SHG is a Korean bank with no code in EDGAR.
LEFT_OUT = frozenset({"MVBF", "SHG"})
FILLER = frozenset({"inc", "corp", "corporation", "co", "company", "the", "new", "ltd",
                    "incorporated", "md", "de", "pa", "va", "nc", "ca"})  # fmt: skip
NOT_COMMON = re.compile(r"\bdep(?:ositary)?\b|\bsh[rs]s?\b|\bpfd\b|preferred|\bnotes?\b|%", re.I)
BASKET = "small-banks"
# The dates to read of a price series with false bars outside them. CARO, OBT and OPHC have a close
# that a split was wrongly applied to. LBC and WMPN have quotes from before they listed. FFNW's last
# payout is on a day when its price no longer moved, so it would count twice.
WINDOWS = {"CARO": "2014-11-18..", "FFNW": "..2025-04-22", "LBC": "2017-12-08..",
           "OBT": "2018-03-01..", "OPHC": "2013-06-04..", "WMPN": "2021-03-25.."}  # fmt: skip
PRICES, EDGAR, XBRL = "alpha-vantage-prices", "sec-edgar", "sec-xbrl"


def key(name: str) -> str:
    """A company's name with no suffix, state or punctuation, so two sources' names compare.

    Args:
        name: The name.

    Returns:
        Its other words, in lower case.

    Examples:
        >>> key("FNB CORP /VA/") == key("Fnb Corp.")
        True
        >>> key("Farmers &amp; Merchants Bank")
        'farmers and merchants bank'
    """
    text = re.sub(r"/.*?/|\(.*?\)", "", html.unescape(name).lower()).replace("&", " and ")
    return " ".join(w for w in re.sub(r"[^a-z0-9 ]", "", text).split() if w not in FILLER)


def companies(get: Get, code: str) -> dict[str, str]:
    """The US companies that EDGAR lists under a SIC code, and that filed a 10-K.

    Args:
        get: Reads one URL of the SEC's.
        code: The SIC code.

    Returns:
        Each one's name, by CIK.
    """
    out: dict[str, str] = {}
    for page in range(MAX_PAGES):
        url = LIST.format(code=code, count=PAGE, start=page * PAGE)
        entries = ENTRY.findall(get(url).decode("latin-1"))
        for entry in entries:
            if not FOREIGN.search(entry) and (found := COMPANY.search(entry)):
                out[str(int(found[1]))] = found[2]
        if len(entries) < PAGE:
            break
    return out


def early_value(text: str) -> tuple[str, float] | None:
    """A stock's first month from :data:`START`, and its mean traded value a day after it.

    Args:
        text: The CSV of its monthly bars.

    Returns:
        The month (YYYY-MM) and the value in USD over its first :data:`MONTHS` months. None when
        it has fewer months.
    """
    bars = csv.DictReader(io.StringIO(text))
    rows = sorted((r["timestamp"][:7], float(r["close"]) * float(r["volume"]))
                  for r in bars if r["timestamp"][:7] >= START)  # fmt: skip
    if len(rows) < MONTHS:
        return None
    return rows[0][0], sum(v for _, v in rows[:MONTHS]) / (MONTHS * SESSIONS)


def chosen(listing: Iterable[Mapping[str, str]], banks: Mapping[str, str],
           early: Mapping[str, tuple[str, float]],
           listed: Mapping[str, str]) -> dict[str, tuple[str, str]]:  # fmt: skip
    """The small banks, one share class for each company.

    A company with two symbols keeps the one whose prices start first, then the shorter symbol.

    Args:
        listing: The listing's rows, with ``symbol``, ``name`` and ``delistingDate``.
        banks: Each bank's name in EDGAR, by CIK.
        early: Each stock's first month and early traded value (:func:`early_value`).
        listed: The CIK of each symbol that trades today. A listed stock whose name matches a
            bank, but whose symbol is another company's, is left out, with every other stock of
            its name. A symbol that isn't here stays, because its company can have left lately.

    Returns:
        Each member's CIK and name, by symbol, in order.
    """
    ciks: dict[str, list[str]] = {}
    for cik, name in banks.items():
        ciks.setdefault(key(name), []).append(cik)
    rows = list(listing)
    others = {key(r["name"]) for r in rows if r["delistingDate"] == "null"
              and listed.get(r["symbol"]) not in (None, *ciks.get(key(r["name"]), []))}  # fmt: skip
    classes: dict[str, list[tuple[str, int, str, str]]] = {}
    for row in rows:
        symbol, name = row["symbol"], row["name"]
        match = ciks.get(key(name), [])
        if (len(match) == 1 and symbol in early and not NOT_COMMON.search(name)
                and key(name) not in others):  # fmt: skip
            entry = (early[symbol][0], len(symbol), symbol, name)
            classes.setdefault(match[0], []).append(entry)
    firsts = {cik: min(entries) for cik, entries in classes.items()}
    out = {symbol: (cik, name) for cik, (_, _, symbol, name) in firsts.items()
           if symbol not in LEFT_OUT and early[symbol][1] < MOST}  # fmt: skip
    return dict(sorted(out.items()))


def prices_of(symbol: str) -> str:
    """A bank's symbol in ``alpha-vantage-prices``, with its window of true bars.

    Args:
        symbol: Its symbol.

    Returns:
        The symbol, with a window when it is in :data:`WINDOWS`.

    Examples:
        >>> prices_of("LBC"), prices_of("ABCB")
        ('LBC@2017-12-08..', 'ABCB')
    """
    return f"{symbol}@{WINDOWS[symbol]}" if symbol in WINDOWS else symbol


def reports(store: Store, symbol: str, cik: str) -> bool:
    """Whether a bank has what an earnings surprise needs, from the SEC.

    Args:
        store: A store with its prices, its filings and its accounts.
        symbol: Its symbol.
        cik: Its CIK.

    Returns:
        True when it has a quarterly EPS, and an earnings 8-K between its first and last price.
    """
    prices = [bar.time for bar in store.bars(Source(PRICES, prices_of(symbol)))]
    eps = store.bars(Source(XBRL, f"{cik}.{EPS_FIELD}"))
    return bool(prices and eps) and any(
        RELEASE_ITEM in bar.values and prices[0] <= bar.time <= prices[-1]
        for bar in store.bars(Source(EDGAR, cik)))  # fmt: skip


def clash(registry: Any, symbol: str, cik: str) -> bool:
    """Whether the registry's ticker of this id is another company, or has other prices.

    Args:
        registry: The registry (``units.Registry``).
        symbol: The bank's symbol.
        cik: Its CIK.

    Returns:
        True when the ticker is there with no Alpha Vantage prices of its own symbol, or with
        another CIK.
    """
    if symbol not in registry.tickers:
        return False
    sources = {s.dataset: s.symbol for s in registry.tickers[symbol].sources}
    return sources.get(PRICES) != prices_of(symbol) or sources.get(EDGAR, cik) != cik


def new_ticker(symbol: str, cik: str, name: str, venue: str, bps: float | None) -> str:
    """A bank's ticker file.

    Args:
        symbol: Its symbol.
        cik: Its CIK.
        name: Its name.
        venue: The exchange.
        bps: Its quoted spread of 2013 in basis points, or None when the file has none.

    Returns:
        The YAML.
    """
    lines = [f"name: {json.dumps(name)}", "market: equities", f"venue: {json.dumps(venue)}",
             "regulated: true", "currency: USD", "sources:"]  # fmt: skip
    for dataset, own in ((PRICES, prices_of(symbol)), (EDGAR, cik), (XBRL, cik)):
        lines += [f"  - dataset: {dataset}", f'    symbol: "{own}"']
    if bps is not None:
        lines += ["spread:", f"  bps: {bps:g}", f"  since: {SINCE}", f"  source: {SEC_PAGE}",
                  f"  checked: {CHECKED}"]  # fmt: skip
    return "\n".join(lines) + "\n"


def with_accounts(text: str, cik: str) -> str:
    """A ticker's file with the filings and the accounts that the rule reads.

    Args:
        text: The file's text, with a ``sources`` list.
        cik: The company's CIK.

    Returns:
        The text with each missing source at the end of the list.
    """
    lines = text.splitlines()
    first = lines.index("sources:") + 1
    last = next((i for i in range(first, len(lines)) if not lines[i].startswith(" ")), len(lines))
    for dataset in (XBRL, EDGAR):  # each goes in before the last one, so EDGAR comes first
        if f"  - dataset: {dataset}" not in lines:
            lines[last:last] = [f"  - dataset: {dataset}", f'    symbol: "{cik}"']
    return "\n".join(lines) + "\n"


def basket(members: Sequence[str]) -> str:
    """The basket's file.

    Args:
        members: The symbols, in order.

    Returns:
        The YAML.
    """
    text = (f"The {len(members)} US banks that traded under USD 10 million a day over their first "
            "12 months from January 2013, delisted ones included (#4954). A bank is a stock whose "
            "name matches one company under SIC 6021, 6022, 6035 or 6036, with a quarterly EPS "
            "and an earnings 8-K at the SEC. Later size and later "
            "returns choose nothing. MVBF is not here, because the idea that this basket tests "
            "came from it. Banks delisted before 2014 are missing.")  # fmt: skip
    rows = [f"name: {json.dumps('Small US banks')}", f"description: {json.dumps(text)}",
            "kind: set", "members: ["]  # fmt: skip
    line = " "
    for member in members:
        if len(line) + len(member) + 2 > 98:
            rows.append(line)
            line = " "
        # YAML 1.1 reads these words as true or false
        line += f' "{member}",' if member in ("ON", "NO", "Y", "N", "YES", "OFF") else f" {member},"
    return "\n".join([*rows, line.removesuffix(","), "]"]) + "\n"


def edgar_lists(kept: Path) -> dict[str, dict[str, str]]:
    """EDGAR's banks, and the companies of the symbols that trade today.

    Args:
        kept: The file that keeps both lists. It is written when it isn't there.

    Returns:
        ``banks``, each bank's name by CIK, and ``listed``, each symbol's CIK.
    """
    if not kept.is_file():
        get = limited(retried(fetchers._sec), GAP)
        with ThreadPoolExecutor(len(CODES)) as pool:
            lists = list(pool.map(partial(companies, get), CODES))
        listed = {r["ticker"]: str(r["cik_str"]) for r in json.loads(get(CIKS)).values()}
        banks = {cik: name for part in lists for cik, name in part.items()}
        kept.write_text(json.dumps({"banks": banks, "listed": listed}), encoding="utf-8")
    found: dict[str, dict[str, str]] = json.loads(kept.read_text(encoding="utf-8"))
    return found


def main(args: Sequence[str] | None = None) -> int:
    """Write the basket and its tickers.

    Args:
        args: The command's arguments, or None for ``sys.argv``.

    Returns:
        0.
    """
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("archive", type=Path, help="the SEC's ZIP of 2013 spreads")
    parser.add_argument("--root", type=Path, default=ROOT, help="event_wide_pull's staging folder")
    parser.add_argument("--store", type=Path, help="a store with the members' series")
    parser.add_argument("--registry", type=Path, default=Path("registry"))
    given = parser.parse_args(args)
    edgar = edgar_lists(given.root / "banks.json")
    listing = json.loads((given.root / "listing.json").read_text(encoding="utf-8"))
    early = {r["symbol"]: found for r in listing if (found := early_value(
        (given.root / "monthly" / f"{r['symbol']}.txt").read_text(encoding="utf-8")))}  # fmt: skip
    members = chosen(listing, edgar["banks"], early, edgar["listed"])
    if given.store is not None:
        store = Store(given.store)
        silent = [s for s, (cik, _) in members.items() if not reports(store, s, cik)]
        print(f"{len(silent)} have no earnings 8-K or no EPS: {silent}")
        members = {s: found for s, found in members.items() if s not in silent}
    registry, spreads = units.load(given.registry), medians(given.archive)
    venues = {r["symbol"]: r["exchange"] for r in listing}
    clashes = [s for s, (cik, _) in members.items() if clash(registry, s, cik)]
    for symbol in clashes:
        del members[symbol]
    for symbol, (cik, name) in members.items():
        path = given.registry / "tickers" / f"{symbol}.yaml"
        if path.is_file():
            path.write_text(with_accounts(path.read_text(), cik))
        else:
            quoted = symbol in spreads and early[symbol][0] <= QUOTED
            bps = round(spreads[symbol], 2) if quoted else None
            path.write_text(new_ticker(symbol, cik, name, venues[symbol], bps))
    (given.registry / "baskets" / f"{BASKET}.yaml").write_text(basket(list(members)))
    print(f"{len(members)} small banks; left out for another ticker's id: {clashes}")
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
