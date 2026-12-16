"""The pure measures of the paper on the strategy ``accruals-sp100`` (#2392).

``scripts/accruals_study.py`` runs the harness and gives these functions the rule's books and
the runs' daily returns. Each function reads plain lists, so the tests can check it on small
inputs. :func:`variant` changes the registered rule for one diagnostic run, and :func:`until`
cuts the stored lines at the record's last bar.
"""

from __future__ import annotations

import copy
import math
import random
import statistics
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import replace
from datetime import datetime
from typing import Any

from open_familyoffice import units

ANN = 252.0  # US stocks trade on about 252 days a year, so a year has 252 daily periods
PAIRS = (("GOOG", "GOOGL"),)  # two share classes of one company in the universe
Z_TEST = 1.6449  # one-sided 5% test
Z_POWER = 0.8416  # 80% power
ALL = 1000  # a count of names above the universe's, so the book holds every scored member
LEFT_OUT = ("AMZN", "META")  # the two names whose non-cash charges the issue asks about


def equal(book: Sequence[str]) -> dict[str, float]:
    """Equal weights on the names of a book.

    Args:
        book: The names.

    Returns:
        One weight of 1/n for each name, or no weights for an empty book.
    """
    return {name: 1.0 / len(book) for name in book}


def random_books(scored: Sequence[Sequence[str]], size: int, draws: int,
                 seed: int) -> list[list[list[str]]]:  # fmt: skip
    """Random books drawn from each decision's scored members.

    Each draw takes ``size`` names at random from each decision's scored members, or all of
    them when there are fewer. So a random book holds the same count of names as the rule's.

    Args:
        scored: For each decision, the members that had a score.
        size: The names a book holds.
        draws: The count of random books.
        seed: The seed of the draws.

    Returns:
        One list of books for each draw, with one sorted book for each decision.
    """
    rng = random.Random(seed)
    return [[sorted(rng.sample(sorted(names), min(size, len(names)))) for names in scored]
            for _ in range(draws)]  # fmt: skip


def held_counts(books: Sequence[Mapping[str, float]]) -> list[tuple[str, int]]:
    """How many books held each name, the most held first.

    Args:
        books: The weights of each decision.

    Returns:
        (name, count) pairs, by count, then by name.
    """
    counts = Counter(name for book in books for name, w in book.items() if w > 0)
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def doubled(books: Sequence[Mapping[str, float]],
            pairs: Sequence[tuple[str, str]] = PAIRS) -> int:  # fmt: skip
    """The count of books that held both share classes of one company.

    Args:
        books: The weights of each decision.
        pairs: The pairs of share classes.

    Returns:
        The count of books with both names of any pair.
    """
    return sum(any(a in book and b in book for a, b in pairs) for book in books)


def overlap(a: Sequence[Mapping[str, float]], b: Sequence[Mapping[str, float]]) -> float:
    """The mean share of one run's names that another run also held, decision by decision.

    Args:
        a: The first run's weights at each decision.
        b: The second run's weights at the same decisions.

    Returns:
        The mean, over the decisions where ``a`` holds a name, of |a ∩ b| / |a|.
    """
    shares = [len(x.keys() & y.keys()) / len(x) for x, y in zip(a, b, strict=True) if x]
    return statistics.fmean(shares)


def paired_t(a: Sequence[float], b: Sequence[float]) -> dict[str, float]:
    """The mean gap between two runs' returns over the same periods, and its t-statistic.

    Args:
        a: The first run's return in each period.
        b: The second run's return in the same periods.

    Returns:
        The mean gap, its standard error, the t-statistic, the share of periods where ``a``
        beat ``b``, and the count of periods.
    """
    gaps = [x - y for x, y in zip(a, b, strict=True)]
    se = statistics.stdev(gaps) / math.sqrt(len(gaps))
    mean = statistics.fmean(gaps)
    return {"mean": mean, "se": se, "t": mean / se,
            "wins": sum(g > 0 for g in gaps) / len(gaps), "periods": len(gaps)}  # fmt: skip


def span_indices(times: Sequence[str], start: str, end: str) -> list[int]:
    """The indices of the times whose day is from ``start`` to ``end``, both included.

    Args:
        times: ISO times.
        start: The first day, as YYYY-MM-DD.
        end: The last day, as YYYY-MM-DD.

    Returns:
        The indices.
    """
    return [i for i, t in enumerate(times) if start <= t[:10] <= end]


def quarter_label(at: str) -> str:
    """The quarter of an ISO time, as YYYY-Qn.

    Args:
        at: The ISO time.

    Returns:
        The label.
    """
    return f"{at[:4]}-Q{(int(at[5:7]) - 1) // 3 + 1}"


def frames(books: Sequence[Mapping[str, float]], starts: Sequence[str],
           names: Sequence[str]) -> list[dict[str, Any]]:  # fmt: skip
    """For each decision, which of the given names the book held, and the running counts.

    Args:
        books: The rule's weights at each decision.
        starts: The decisions' ISO times.
        names: The names to follow.

    Returns:
        One ``{"quarter", "held", "counts"}`` row for each decision. ``held`` lists the
        followed names in the book, and ``counts`` the books so far that held each.
    """
    counts = dict.fromkeys(names, 0)
    out = []
    for book, at in zip(books, starts, strict=True):
        held = [n for n in names if n in book]
        for n in held:
            counts[n] += 1
        out.append({"quarter": quarter_label(at), "held": held, "counts": dict(counts)})
    return out


def information_ratio(a: Sequence[float], b: Sequence[float], ann: float = ANN) -> float:
    """The yearly information ratio of one run over another: the Sharpe ratio of the difference.

    Args:
        a: The first run's daily returns.
        b: The second run's daily returns, on the same days.
        ann: The periods in a year.

    Returns:
        The mean daily difference over its standard deviation, times the root of ``ann``.
    """
    gaps = [x - y for x, y in zip(a, b, strict=True)]
    return statistics.fmean(gaps) / statistics.stdev(gaps) * math.sqrt(ann)


def years_for(ratio: float) -> float | None:
    """The years of paper trade that a yearly ratio needs, or None for a ratio of 0 or less.

    This is the length of the ``paper-trading-length`` paper: a one-sided test at 5% with 80%
    power needs (z_α + z_β)² / S² years.

    Args:
        ratio: The yearly Sharpe ratio or information ratio S.

    Returns:
        The years, or None when no length can show the edge.
    """
    return (Z_TEST + Z_POWER) ** 2 / ratio**2 if ratio > 0 else None


def until(data: Mapping[Any, Sequence[dict[str, Any]]],
          end: str) -> dict[Any, list[dict[str, Any]]]:  # fmt: skip
    """Each series' stored lines up to the record's last bar (#2398).

    A bar after the record's last bar can have been public before the record's run time. But
    the record's store did not yet hold it. Such a bar makes the rule's
    run longer than the record, and changes the return on the record's last bar.

    Args:
        data: Each series' stored lines, each with its ``time``.
        end: The record's last bar, as an ISO time.

    Returns:
        Each series' lines whose time is not after ``end``.
    """
    cut = datetime.fromisoformat(end)
    return {k: [x for x in v if datetime.fromisoformat(x["time"]) <= cut]
            for k, v in data.items()}  # fmt: skip


def _filed(name: str) -> dict[str, Any]:
    """The rule's node for one filed field.

    Args:
        name: The field.

    Returns:
        The node.
    """
    return {"filed": {"field": name}}


def variant(unit: units.Strategy, name: str) -> units.Strategy:
    """The unit with one thing changed, for one diagnostic run.

    Args:
        unit: The registered unit.
        name: ``scored`` holds every scored member, ``high`` the highest accruals,
            ``depreciation`` scores with depreciation added back, ``noncash`` with depreciation
            and pay in shares added back (#2398), and ``without`` never holds the names in
            :data:`LEFT_OUT`.

    Returns:
        The changed unit.

    Raises:
        ValueError: The name is not one of the five above.
    """
    rule = copy.deepcopy(unit.rule) or {}
    cfo, ni, assets = _filed("operating_cash_flow"), _filed("net_income"), _filed("assets")
    if name == "scored":
        return replace(unit, parameters={**unit.parameters, "holdings": ALL})
    if name == "high":
        # Net income less cash from operations: the highest accruals rank first.
        rule["score"] = {"ratio": {"a": {"difference": {"a": ni, "b": cfo}}, "b": assets}}
        return replace(unit, rule=rule)
    if name == "depreciation":
        # Cash from operations less net income less depreciation: depreciation added back to
        # the accruals, which leaves mostly working-capital and other non-cash items.
        less = {"difference": {"a": {"difference": {"a": cfo, "b": ni}},
                               "b": _filed("depreciation")}}  # fmt: skip
        rule["score"] = {"ratio": {"a": less, "b": assets}}
        return replace(unit, rule=rule)
    if name == "noncash":
        # Depreciation and pay in shares both added back (#2398): the two large non-cash
        # charges of AMZN and META.
        less = {"difference": {"a": {"difference": {"a": {"difference": {"a": cfo, "b": ni}},
                                                    "b": _filed("depreciation")}},
                               "b": _filed("share_based_compensation")}}  # fmt: skip
        rule["score"] = {"ratio": {"a": less, "b": assets}}
        return replace(unit, rule=rule)
    if name == "without":
        return replace(unit, tickers=tuple(t for t in unit.tickers if t not in LEFT_OUT))
    raise ValueError(f"no variant {name!r}")
