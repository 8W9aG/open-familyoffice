"""What a home in England and Wales returned to its owner, after every cost and tax (#1714).

It runs after ``scripts/property_pull.py``::

    uv run python scripts/property_study.py

It writes :data:`OUT`. A home is bought in every month since January 1995, in each region and of
each type, and held for 5, 10 and 20 years. The same money goes into funds and cash at the same
times. Then a sample of the homes that really sold twice is replayed, one by one.
"""

from __future__ import annotations

import argparse
import io
import json
import sys
import zipfile
from collections.abc import Mapping
from dataclasses import replace
from datetime import date, datetime
from pathlib import Path
from typing import Any

import duckdb
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from labinacan.progress import Stages  # noqa: E402
from property_pull import CELLS, MONTHS, SHORTEST, STAGING  # noqa: E402

from open_familyoffice.property import funds, taxes  # noqa: E402
from open_familyoffice.property.funds import Fund  # noqa: E402
from open_familyoffice.property.replay import Homes, Market, Outcome, Terms, replay  # noqa: E402
from open_familyoffice.property.taxes import Floats  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "analyses" / "property.jsonl"
HOLDS = (5, 10, 20)  # years
CASH, LOAN, COMPANY = Terms(), Terms(loan=0.75), Terms(company=True)
OWNERS = {"cash": CASH, "mortgage": LOAN, "company": COMPANY,
          "company, mortgage": replace(LOAN, company=True)}  # fmt: skip
CHANGE = 0.25  # how much higher or lower the running costs are in the checks
RUNNING = ("empty", "agent", "upkeep", "flat_upkeep", "service", "insurance")
SAMPLE = 20  # one pair of sales in this many is replayed
NEAR = 6  # a home held for within this many months of a hold counts for it
DIVIDENDS, FEE = 0.02, 0.002  # the yearly payout and fee assumed for the shares of the world
MEASURED = taxes.number(date(2005, 1, 1))  # before it, no region has its own index of rents
ERAS = {"all": slice(None), "before 2005": slice(MEASURED),
        "since 2005": slice(MEASURED, None)}  # fmt: skip
QUANTILES = (0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)
Paths = Mapping[str, Any]


def scaled(terms: Terms, factor: float) -> Terms:
    """The terms with every running cost higher or lower.

    Args:
        terms: The terms.
        factor: What each cost is multiplied by.

    Returns:
        The new terms.
    """
    return replace(terms, **{name: getattr(terms, name) * factor for name in RUNNING})


def market(paths: Paths) -> Market:
    """The paths that the homes follow.

    Args:
        paths: ``paths.npz``.

    Returns:
        The market.
    """
    return Market(
        paths["index"], paths["average"], paths["rent"],
        np.array([region == "Wales" for region, _ in CELLS]),
        np.array([kind == "flat" for _, kind in CELLS]),
        paths["mortgage"], paths["bills"], paths["prices"])  # fmt: skip


def typical(m: Market, years: int) -> Homes:
    """The typical home of each cell, bought in every month that leaves time to hold it.

    Args:
        m: The market.
        years: How long each one is held.

    Returns:
        The homes: all the months of the first cell, then of the next.
    """
    starts = MONTHS - years * 12
    cell = np.repeat(np.arange(len(CELLS)), starts)
    bought = np.tile(np.arange(starts), len(CELLS))
    sold = bought + years * 12
    price = m.average[cell, bought]
    return Homes(cell, bought, sold, price, price * m.index[cell, sold] / m.index[cell, bought])


def equities(text: str, dollars: Floats) -> Fund:
    """The shares of the developed world, in pounds.

    Args:
        text: Kenneth French's monthly file of the developed markets, in percent and dollars.
        dollars: The dollars that a pound buys at the end of each month.

    Returns:
        The fund.
    """
    total = np.full(MONTHS, np.nan)
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 5 and len(parts[0]) == 6 and parts[0].isdigit():
            month = taxes.number(date(int(parts[0][:4]), int(parts[0][4:]), 1))
            if 0 < month < MONTHS:
                back = dollars[month - 1] / dollars[month]
                total[month] = (1 + (float(parts[1]) + float(parts[4])) / 100) * back - 1
    payout = np.full(MONTHS, DIVIDENDS / 12)
    return Fund(total - payout, payout, fee=FEE)


def gilts(yields: Floats) -> Fund:
    """A 10-year UK government bond, sold each month for a new one.

    Args:
        yields: The 10-year par yield of each month.

    Returns:
        The fund. Its gain is free of tax, and its interest isn't.
    """
    growth, payout = np.full(MONTHS, np.nan), np.full(MONTHS, np.nan)
    was, now = yields[:-1], yields[1:]
    left = (1 + now / 2) ** (-2 * (10 - 1 / 12))
    growth[1:], payout[1:] = was / now * (1 - left) + left - 1, was / 12
    return Fund(growth, payout, interest=True, exempt=True)


def listed(bars: list[Any], dollars: Floats | None = None) -> Fund:
    """A listed fund, from its first dividend on.

    Yahoo has no dividends for the first years of the UK's fund, so they don't count.

    Args:
        bars: Each day's time and values.
        dollars: The dollars that a pound buys, for a fund in dollars.

    Returns:
        The fund.
    """
    close, paid = np.full(MONTHS, np.nan), np.zeros(MONTHS)
    first = None
    for time, values in bars:
        month = taxes.number(datetime.fromisoformat(time).date())
        if 0 <= month < MONTHS and np.isfinite(values["Close"]):
            close[month] = values["Close"]
            paid[month] += values.get("Dividends", 0)
            first = month if first is None and paid[month] else first
    rate = np.ones(MONTHS) if dollars is None else dollars
    growth, payout = np.full(MONTHS, np.nan), np.full(MONTHS, np.nan)
    growth[1:] = close[1:] / close[:-1] * rate[:-1] / rate[1:] - 1
    payout[1:] = paid[1:] / close[:-1] * rate[:-1] / rate[1:]
    growth[:first] = np.nan
    return Fund(growth, payout)


def alternatives(raw: Path, paths: Paths) -> dict[str, Fund]:
    """What else the money could buy.

    Args:
        raw: The folder of the pulled files.
        paths: ``paths.npz``.

    Returns:
        Each fund by its name.
    """
    with zipfile.ZipFile(io.BytesIO((raw / "equities.zip").read_bytes())) as archive:
        text = archive.read(archive.namelist()[0]).decode("latin-1")
    uk, us = (json.loads((raw / f"{name}.json").read_text()) for name in ("IUKP.L", "IYR"))
    bills = paths["bills"] / 12
    return {
        "equities": equities(text, paths["dollars"]), "gilts": gilts(paths["gilt"]),
        "cash": Fund(np.zeros(MONTHS), np.append(np.nan, bills[1:]), interest=True, exempt=True,
                     cost=0.0),
        "UK REITs": listed(uk), "US REITs": listed(us, paths["dollars"]),
    }  # fmt: skip


def yearly(multiple: Floats, years: float) -> Floats:
    """The yearly return of a multiple.

    Args:
        multiple: What one pound became.
        years: In how many years.

    Returns:
        The return, -1 when nothing is left.
    """
    return np.asarray(np.maximum(multiple, 0) ** (1 / years) - 1)


def spread(values: Floats) -> dict[str, Any]:
    """The distribution of some yearly returns.

    Args:
        values: The returns, with nan where there is none.

    Returns:
        The count, the mean and the quantiles.
    """
    known = values[np.isfinite(values)]
    return {"count": len(known), "mean": float(known.mean()),
            "quantiles": {str(q): float(np.quantile(known, q)) for q in QUANTILES}}  # fmt: skip


def portfolio(found: Outcome, weights: Floats) -> Floats:
    """What one pound became when it was spread over every cell.

    Args:
        found: The outcomes of :func:`typical`.
        weights: The part of the money in each cell.

    Returns:
        The multiple for each month of purchase.
    """
    multiples = (found.final / found.paid).reshape(len(CELLS), -1)
    return np.asarray(weights @ multiples)


def homes(m: Market, weights: Floats, others: Mapping[str, Fund]) -> list[dict[str, Any]]:
    """The typical home against the alternatives, for each time held.

    Args:
        m: The market.
        weights: The part of the money in each cell.
        others: The alternatives.

    Returns:
        A line for each owner and hold, for each cell, for each alternative and for the parts
        of the result.
    """
    lines: list[dict[str, Any]] = []
    for years in HOLDS:
        bought = np.arange(MONTHS - years * 12)
        rival = {name: funds.hold(f, bought, years * 12, m.prices) for name, f in others.items()}
        lines += [{"kind": "alternative", "name": name, "years": years,
                   **spread(yearly(got, years))}
                  for name, got in rival.items() if np.isfinite(got).any()]  # fmt: skip
        picked = typical(m, years)
        cells: list[dict[str, Any]] = [
            {"kind": "cell", "years": years, "region": region, "type": kind, "owners": {}}
            for region, kind in CELLS]  # fmt: skip
        for owner, terms in OWNERS.items():
            found = replay(m, picked, terms)
            every = portfolio(found, weights)
            for era, months in ERAS.items():
                if not every[months].size:
                    continue
                lines.append({"kind": "home", "owner": owner, "years": years, "bought": era,
                              **spread(yearly(every[months], years)),
                              "against": against(every[months], {
                                  k: got[months] for k, got in rival.items()}, years)})  # fmt: skip
            for line, own in zip(cells, found.yearly.reshape(len(CELLS), -1), strict=True):
                line["owners"][owner] = spread(own)
            lines.append(parts(found, picked, weights, owner, years))
            if owner in ("cash", "mortgage"):
                lines += starts(yearly(every, years), rival, owner, years)
        lines += cells
    return lines


def against(home: Floats, rival: Mapping[str, Floats], years: int) -> dict[str, Any]:
    """The home and each alternative over the months for which there are both.

    Args:
        home: What one pound became in homes, for each month of purchase.
        rival: What it became in each alternative.
        years: How long each one is held.

    Returns:
        For each alternative, the mean yearly returns and the share of the months in which the
        home did better.
    """
    out = {}
    for name, got in rival.items():
        both = np.isfinite(got)
        if both.any():
            out[name] = {"months": int(both.sum()), "home": float(yearly(home[both], years).mean()),
                         "other": float(yearly(got[both], years).mean()),
                         "beats": float((home[both] > got[both]).mean())}  # fmt: skip
    return out


def parts(found: Outcome, picked: Homes, weights: Floats, owner: str,
          years: int) -> dict[str, Any]:  # fmt: skip
    """Where the money went, as a part of the price paid.

    Args:
        found: The outcomes.
        picked: The homes.
        weights: The part of the money in each cell.
        owner: The owner's name.
        years: How long the homes were held.

    Returns:
        The line, with the mean over the months of purchase.
    """
    sums = {"growth": picked.sale - picked.price, "rent": found.rent, "costs": found.costs,
            "interest": found.interest, "duty": found.duty, "income_tax": found.income_tax,
            "gains_tax": found.gains_tax, "paid": found.paid, "final": found.final}  # fmt: skip
    return {"kind": "parts", "owner": owner, "years": years} | {
        name: float((weights @ (x / picked.price).reshape(len(CELLS), -1)).mean())
        for name, x in sums.items()}  # fmt: skip


def starts(home: Floats, rival: Mapping[str, Floats], owner: str,
           years: int) -> list[dict[str, Any]]:  # fmt: skip
    """The yearly returns by the year of purchase.

    Args:
        home: The home's yearly return for each month of purchase.
        rival: What one pound became in each alternative.
        owner: The owner's name.
        years: How long each one is held.

    Returns:
        A line for each year, with the mean of its months.
    """
    lines = []
    for first in range(0, len(home), 12):
        months = slice(first, first + 12)
        got = {name: float(yearly(x[months], years).mean()) for name, x in rival.items()
               if np.isfinite(x[months]).all()}  # fmt: skip
        lines.append({"kind": "start", "owner": owner, "years": years,
                      "bought": taxes.FIRST + first // 12, "home": float(home[months].mean()),
                      **got})  # fmt: skip
    return lines


def checks(m: Market, weights: Floats) -> list[dict[str, Any]]:
    """The 10-year hold with other assumptions.

    Args:
        m: The market.
        weights: The part of the money in each cell.

    Returns:
        A line for each change.
    """
    changed = {
        "as in the study": lambda t: t,
        "running costs a quarter lower": lambda t: scaled(t, 1 - CHANGE),
        "running costs a quarter higher": lambda t: scaled(t, 1 + CHANGE),
        "8 months to sell": lambda t: replace(t, delay=8),
        "no margin on the loan": lambda t: replace(t, margin=0.0),
        "half of the price borrowed": lambda t: replace(t, loan=t.loan * 2 / 3),
    }
    picked = typical(m, 10)
    past = np.minimum(np.arange(MONTHS) / MEASURED, 1)
    lower = replace(m, rent=m.rent * (1 - CHANGE * (1 - past)))
    changed["rents of 1995 a quarter lower"] = lambda t: t
    return [{"kind": "check", "owner": owner, "years": 10, "change": name,
             **spread(yearly(portfolio(replay(lower if "rents" in name else m, picked,
                                               change(terms)), weights), 10))}
            for owner, terms in (("cash", CASH), ("mortgage", LOAN))
            for name, change in changed.items()]  # fmt: skip


def sample(root: Path) -> tuple[Homes, Any, int]:
    """Some of the homes that sold twice.

    Args:
        root: The staging folder.

    Returns:
        One pair in :data:`SAMPLE`, whether each home was new, and how many pairs there are.
    """
    with duckdb.connect() as db:
        rows = db.execute("SELECT cell, bought, sold, price, sale, new FROM read_parquet(?)",
                          [str(root / "pairs.parquet")]).fetchnumpy()  # fmt: skip
    cell, bought, sold = (np.asarray(rows[k][::SAMPLE], np.int64)
                          for k in ("cell", "bought", "sold"))  # fmt: skip
    price, sale = (np.asarray(rows[k][::SAMPLE], np.float64) for k in ("price", "sale"))
    new = np.asarray(rows["new"][::SAMPLE], np.bool_)
    return Homes(cell, bought, sold, price, sale), new, len(rows["cell"])


def singles(m: Market, picked: Homes, new: Any, shares: Fund) -> list[dict[str, Any]]:
    """What the owners of single homes had, beside the typical home of the same dates.

    Args:
        m: The market.
        picked: The homes.
        new: Whether each one was new when it was bought.
        shares: The equities, bought at the same times.

    Returns:
        A line for each owner, hold and group of homes.
    """
    lines = []
    held = picked.sold - picked.bought
    for years in HOLDS:
        own = np.flatnonzero(abs(held - years * 12) <= NEAR)
        if not own.size:
            continue
        real = Homes(*(getattr(picked, k)[own] for k in ("cell", "bought", "sold", "price",
                                                         "sale")))  # fmt: skip
        moved = m.index[real.cell, real.sold] / m.index[real.cell, real.bought]
        usual = replace(real, sale=real.price * moved)
        rival = np.zeros(len(own))
        for months in np.unique(held[own]):
            same = held[own] == months
            rival[same] = funds.hold(shares, real.bought[same], int(months), m.prices)
        gap = np.log(real.sale / usual.sale)
        for owner, terms in (("cash", CASH), ("mortgage", LOAN)):
            got, typical_one = replay(m, real, terms), replay(m, usual, terms)
            multiple = got.final / got.paid
            for group, w in (("all", np.ones(len(own), np.bool_)), ("new", new[own]),
                             ("not new", ~new[own])):  # fmt: skip
                lines.append({
                    "kind": "single", "owner": owner, "years": years, "group": group,
                    **spread(got.yearly[w]), "typical": spread(typical_one.yearly[w]),
                    "lost_money": float((multiple[w] < 1).mean()),
                    "lost_all": float((multiple[w] <= 0).mean()),
                    "typical_lost_money": float((typical_one.final < typical_one.paid)[w].mean()),
                    "beats_equities": float((multiple > rival)[w].mean()),
                    "median_gap": float(np.median(gap[w])), "gap_sd": float(gap[w].std()),
                })  # fmt: skip
    return lines


def facts(root: Path, paths: Paths, pairs: int) -> list[dict[str, Any]]:
    """What the data has, and how the index compares with the official one.

    Args:
        root: The staging folder.
        paths: ``paths.npz``.
        pairs: How many homes sold twice.

    Returns:
        A line for the sales, and one for each cell.
    """
    counts = json.loads((root / "counts.json").read_text())
    lines = [{"kind": "data", **counts, "used_pairs": pairs, "months": MONTHS,
              "shortest_hold_months": SHORTEST}]  # fmt: skip
    years = (MONTHS - 1) / 12
    for n, (region, kind) in enumerate(CELLS):
        price, level, rent = (paths[k][n] for k in ("average", "index", "rent"))
        lines.append({
            "kind": "index", "region": region, "type": kind, "pairs": int(paths["pairs"][n]),
            "growth": float(level[-1] ** (1 / years) - 1),
            "official_growth": float((price[-1] / price[0]) ** (1 / years) - 1),
            "yield_first": float(rent[0] * 12 / price[0]),
            "yield_2015": float(rent[240] * 12 / price[240]),
            "yield_last": float(rent[-1] * 12 / price[-1]),
            "fixed": float(paths["fixed"][n]), "drift_a_year": float(paths["drift"][n] * 12),
        })  # fmt: skip
    return lines


def results(root: Path, out: Path) -> None:
    """Write every line of the results.

    Args:
        root: The staging folder.
        out: The file to write.
    """
    stages = Stages(3)
    with np.load(root / "paths.npz") as kept:
        paths = {name: kept[name] for name in kept.files}
    m, others = market(paths), alternatives(root / "raw", paths)
    weights = paths["pairs"] / paths["pairs"].sum()
    stages.next("the typical home")
    lines = homes(m, weights, others) + checks(m, weights)
    stages.next("single homes")
    picked, new, pairs = sample(root)
    lines += singles(m, picked, new, others["equities"])
    stages.next("the data")
    lines = facts(root, paths, pairs) + lines
    out.write_text("".join(json.dumps(line) + "\n" for line in lines))


def main(argv: list[str] | None = None) -> None:
    """Run the command.

    Args:
        argv: The arguments, or None for the process's.
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=STAGING, help="the staging folder")
    parser.add_argument("--out", type=Path, default=OUT, help="the file to write")
    args = parser.parse_args(argv)
    results(args.root, args.out)


if __name__ == "__main__":
    main()
