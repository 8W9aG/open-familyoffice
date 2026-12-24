"""The results of the paper on coherent prediction-market boards (#3785).

``coherent_ladders_study.py`` makes the boards, and each function here turns them into lines of
``results.jsonl``. This module reads no file and no network, so the tests can check it.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping, Sequence
from itertools import pairwise
from typing import Any

import coherent_ladders_boards as cb
import coherent_ladders_measures as cm
import numpy as np
from weather_kalshi_measures import clustered_mean

from open_familyoffice.costs.costs import VENUES

LADDERS = ("cpi", "payrolls", "fed", "gdp", "btc")
DRAWS, SEED = 10_000, 3785
TIGHT = 0.10  # dollars: the widest spread of a contract on a tight board
SHARES = tuple(k / 10 for k in range(11))  # the weights tried for the outside chance
FEWEST_PAST = 6  # the least settled events before a weight is fitted
GAPS = (0.02, 0.05)  # the trading rule's least edge after fees, in dollars
SETTLE = 2 * cb.DAY  # an event counts as settled this long after its cutoff
FRESH = cb.DAY  # seconds: the oldest candle of a quote on a fresh board
HOUR = 3600  # seconds: the oldest candle of a quote in a fresh trade
EPS = 1e-9
Rows = list[dict[str, Any]]


def fee(price: float) -> float:
    """Kalshi's taker fee of one contract, from an order of 100.

    Args:
        price: The price, in dollars.
    """
    return VENUES["kalshi"].fee(price, 100, False) / 100


def rounded(value: Any) -> Any:
    """A number rounded for the results file, None for a NaN, or the value unchanged.

    Args:
        value: Any value.
    """
    if isinstance(value, float | np.floating):
        return round(float(value), 6) if np.isfinite(value) else None
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, list | tuple):
        return [rounded(v) for v in value]
    return value


def by(rows: Iterable[Mapping[str, Any]], key: str) -> dict[Any, list]:
    """The rows by the value of one field.

    Args:
        rows: The rows.
        key: The field.
    """
    out: dict[Any, list] = {}
    for r in rows:
        out.setdefault(r[key], []).append(r)
    return out


def spread_weights(board: Mapping[str, Any]) -> np.ndarray:
    """The weight of each contract of a board: equal ones where there are no quotes.

    Args:
        board: The board.
    """
    if "bids" not in board:
        return np.ones(len(board["mids"]))
    return cm.weights(np.subtract(board["asks"], board["bids"]))


def samples(ladders: Sequence[Mapping], games: Sequence[Mapping]) -> Rows:
    """The events, the boards and the contracts of each family.

    Args:
        ladders: The ladders' boards.
        games: The football boards.
    """
    out = []
    for family, rows in by([*ladders, *games], "family").items():
        spreads = [a - b for r in rows if "bids" in r
                   for b, a in zip(r["bids"], r["asks"], strict=True)]  # fmt: skip
        out.append({
            "kind": "sample", "family": family, "events": len({r["event"] for r in rows}),
            "boards": len(rows), "contracts": sum(len(r["mids"]) for r in rows),
            "first": min(r["end"] for r in rows), "last": max(r["end"] for r in rows),
            "spread": float(np.mean(spreads)) if spreads else None,
            "median_spread": float(np.median(spreads)) if spreads else None,
        })  # fmt: skip
    return out


def incoherence(boards: Sequence[Mapping], btc: Sequence[Mapping],
                games: Sequence[Mapping]) -> Rows:  # fmt: skip
    """How often midpoints break the rules of a board, and how often quotes do.

    Args:
        boards: The macro boards.
        btc: The Bitcoin boards, which have no quotes.
        games: The football boards.
    """
    out = []
    for family, rows in by([*boards, *btc], "family").items():
        broken = [any(b > a + EPS for a, b in pairwise(r["mids"])) for r in rows]
        moves = [float(np.abs(cm.falling(r["mids"], spread_weights(r)) - r["mids"]).mean())
                 for r in rows]  # fmt: skip
        crossed = [bool(cm.crossings(r["bids"], r["asks"])) for r in rows if "bids" in r]
        out.append({"kind": "incoherence", "family": family, "boards": len(rows),
                    "mids": float(np.mean(broken)), "move": float(np.mean(moves)),
                    "quotes": float(np.mean(crossed)) if crossed else None})  # fmt: skip
    for when, rows in by(games, "when").items():
        total = {k: np.array([sum(r[k]) for r in rows]) for k in ("bids", "mids", "asks")}
        fees = [sum(fee(a) for a in r["asks"]) for r in rows]
        out.append({"kind": "margin", "when": when, "boards": len(rows),
                    **{k: float(v.mean()) for k, v in total.items()},
                    "bids_over": float((total["bids"] > 1 + EPS).mean()),
                    "asks_under": float((total["asks"] < 1 - EPS).mean()),
                    "asks_under_net": float((total["asks"] + fees < 1 - EPS).mean())})  # fmt: skip
    return out


def arbitrage(events: Sequence[Mapping[str, Any]]) -> Rows:
    """The hours in which a macro ladder's quotes lock in a profit, before and after fees.

    Args:
        events: The macro events (``cb.ladders``).
    """
    out = []
    for family, group in by(events, "family").items():
        hours = gross = net = 0
        best, touched, gains = 0.0, set(), {}
        for e in group:
            stamps = range(int(e["end"] - cb.SCAN * cb.DAY), int(e["end"]) + 1, 3600)
            for at in stamps:
                now = [cb.quote_at(q, at) for q in e["quotes"]]
                keep = [i for i, (b, a) in enumerate(now) if cm.usable(b, a)]
                if len(keep) < 2:
                    continue
                hours += 1
                found = cm.crossings([now[i][0] for i in keep], [now[i][1] for i in keep])
                gross += bool(found)
                after = {}
                for i, j, lock in found:
                    ask, bid = now[keep[i]][1], now[keep[j]][0]
                    after[(keep[i], keep[j])] = lock - fee(ask) - fee(1 - bid)
                won = {k: v for k, v in after.items() if v > EPS}
                net += bool(won)
                if won:
                    touched.add(e["event"])
                    best = max(best, *won.values())
                for k, v in won.items():  # one contract of each pair, at its first chance
                    gains.setdefault((e["event"], k), v)
        out.append({"kind": "arbitrage", "family": family, "events": len(group), "hours": hours,
                    "gross": gross / hours, "net": net / hours, "events_net": len(touched),
                    "pairs": len(gains), "best": best,
                    "mean": float(np.mean(list(gains.values()))) if gains else None})  # fmt: skip
    return out


def _curve(board: Mapping[str, Any]) -> np.ndarray:
    """The chances of the Normal curve fitted to a board.

    Args:
        board: The board.
    """
    w = spread_weights(board)
    return cm.curve(board["strikes"], cm.falling(board["mids"], w), w)


def chances(boards: Sequence[Mapping[str, Any]], mapper: Callable = map) -> Rows:
    """The boards with each method's chances: ``raw``, ``level``, ``coherent`` and ``curve``.

    A board with an anchor also has ``anchor``, and ``blend`` when a weight could be fitted. The
    fit reads the scored leads of the family's events that settled before the board's time.

    Args:
        boards: The boards.
        mapper: Maps a function over the boards, such as a process pool's ``map``.
    """
    out = []
    for b, fitted in zip(boards, mapper(_curve, boards), strict=True):
        got = {"raw": np.asarray(b["mids"]), "level": cm.falling(b["mids"]),
               "coherent": cm.falling(b["mids"], spread_weights(b)), "curve": fitted}  # fmt: skip
        if b.get("anchor") is not None:
            got["anchor"] = np.asarray(b["anchor"])
        out.append(dict(b) | {"chance": got})
    for rows in by([r for r in out if "anchor" in r["chance"]], "family").values():
        # The loss of each weight on each scored board, so that each fit is a sum over the past.
        known = [(r["end"] + SETTLE, r["event"], _weighed(r)) for r in rows if scored(r)]
        for r in rows:
            past = [k for k in known if k[0] < r["at"]]
            if len({event for _, event, _ in past}) >= FEWEST_PAST:
                r["share"] = SHARES[int(np.argmin(np.sum([k[2] for k in past], axis=0)))]
                r["chance"]["blend"] = cm.blend(r["chance"]["coherent"], r["chance"]["anchor"],
                                                r["share"])  # fmt: skip
    return out


def _weighed(board: Mapping[str, Any]) -> list[float]:
    """The logarithmic loss of a board's blend at each of :data:`SHARES`.

    Args:
        board: The board, with its ``coherent`` and ``anchor`` chances.
    """
    price, anchor = board["chance"]["coherent"], board["chance"]["anchor"]
    return [cm.losses(cm.blend(price, anchor, s), board["paid"])[1] for s in SHARES]


def scored(board: Mapping[str, Any]) -> bool:
    """Whether a board is at one of its family's scored leads.

    Args:
        board: The board.
    """
    return board["lead"] in (cb.BTC_LEADS if board["family"] == "btc" else cb.LEADS)


def paired(rows: Sequence[Mapping[str, Any]], method: str, against: str) -> dict[str, Any] | None:
    """A method's mean scores against another's, on the boards that have both, by event.

    Args:
        rows: The boards, each with ``chance``.
        method: The method.
        against: The method that it is compared with.

    Returns:
        The two means of each score, and the difference with its 95% interval. A negative
        difference is a better score. None when fewer than two events have both.
    """
    both = [r for r in rows if method in r["chance"] and against in r["chance"]]
    events = by(both, "event")
    if len(events) < 2:
        return None
    out: dict[str, Any] = {"events": len(events), "boards": len(both)}
    for k, score in enumerate(("brier", "log")):
        ours, theirs = (
            np.array([np.mean([cm.losses(r["chance"][m], r["paid"])[k] for r in rs])
                      for rs in events.values()])
            for m in (method, against))  # fmt: skip
        mean, low, high = cm.interval(ours - theirs, DRAWS, SEED)
        out[score] = {"method": float(ours.mean()), "against": float(theirs.mean()),
                      "difference": mean, "low": low, "high": high}  # fmt: skip
    return out


PAIRS = (("level", "raw"), ("coherent", "raw"), ("coherent", "level"),
         ("curve", "coherent"), ("anchor", "coherent"), ("blend", "coherent"))  # fmt: skip


def scores(priced: Sequence[Mapping[str, Any]]) -> Rows:
    """Each method against the step before it, by family, and by lead for all the macro ladders.

    Args:
        priced: The macro and the Bitcoin boards, from :func:`chances`.
    """
    rows, out = [r for r in priced if scored(r)], []
    macro = [r for r in rows if r["family"] != "btc"]
    tight = [r for r in macro if max(np.subtract(r["asks"], r["bids"])) <= TIGHT + EPS]
    wide = [r for r in macro if max(np.subtract(r["asks"], r["bids"])) > TIGHT + EPS]
    broken = [r for r in rows if any(b > a + EPS for a, b in pairwise(r["mids"]))]
    groups = [("macro", macro), ("macro, tight", tight), ("macro, wide", wide),
              ("macro, fresh", [r for r in macro if max(r["ages"]) <= FRESH]), ("broken", broken),
              *[(f, [r for r in rows if r["family"] == f]) for f in LADDERS],
              *[(f"macro, lead {d}", [r for r in macro if r["lead"] == d])
                for d in cb.LEADS]]  # fmt: skip
    for name, group in groups:
        for method, against in PAIRS:
            got = paired(group, method, against)
            if got:
                out.append({"kind": "score", "group": name, "method": method,
                            "against": against} | got)  # fmt: skip
    for family in LADDERS:
        used = [(r["at"], r["share"]) for r in rows if r["family"] == family and "share" in r]
        if used:
            out.append({"kind": "share", "family": family, "boards": len(used),
                        "mean": float(np.mean([s for _, s in used])),
                        "last": max(used)[1]})  # fmt: skip
    return out


def certain(priced: Sequence[Mapping[str, Any]]) -> Rows:
    """How often each repair lowers the Brier score of a macro board that is out of order.

    The outcomes of a ladder are coherent, so the equal repair can't raise it (Predd et al.).
    The repair weighted by the spreads has no such promise in the unweighted score. The line
    also says how many of these boards are tight, and how far the repair moves each kind.

    Args:
        priced: The boards, from :func:`chances`.
    """
    macro = [r for r in priced if "bids" in r and scored(r)]
    broken = [r for r in macro if any(b > a + EPS for a, b in pairwise(r["mids"]))]
    out: dict[str, Any] = {"kind": "certain", "boards": len(broken)}
    for method in ("level", "coherent"):
        gains = [cm.losses(r["chance"]["raw"], r["paid"])[0]
                 - cm.losses(r["chance"][method], r["paid"])[0] for r in broken]  # fmt: skip
        out[method] = float(np.mean(np.array(gains) > 0))
    for name, wanted in (("tight", True), ("wide", False)):
        moves = [float(np.abs(r["chance"]["coherent"] - r["chance"]["raw"]).mean())
                 for r in broken
                 if (max(np.subtract(r["asks"], r["bids"])) <= TIGHT + EPS) == wanted]  # fmt: skip
        out[name] = {"boards": len(moves), "move": float(np.mean(moves)) if moves else None}
    ages = np.array([a for r in macro for a in r["ages"]])
    out["ages"] = {k: float((ages > v).mean())
                   for k, v in (("hour", HOUR), ("day", cb.DAY), ("week", 7 * cb.DAY))}  # fmt: skip
    return [out]


def example(priced: Sequence[Mapping[str, Any]]) -> Rows:
    """The macro board that the repair moves most, for the paper's first figure.

    Args:
        priced: The boards, from :func:`chances`.
    """
    macro = [r for r in priced if "bids" in r and scored(r)]
    r = max(macro, key=lambda r: np.abs(r["chance"]["coherent"] - r["chance"]["raw"]).sum())
    kept = {k: r[k] for k in ("event", "family", "lead", "strikes", "bids", "asks", "paid")}
    return [{"kind": "example"} | kept | {k: r["chance"][k].tolist()
                                          for k in ("raw", "coherent", "curve")}]  # fmt: skip


METHODS: dict[str, Callable[[Sequence[float], np.ndarray], np.ndarray]] = {
    "divide": lambda m, _: cm.divide(m),
    "squares": cm.simplex,
    "equal squares": lambda m, _: cm.simplex(m, np.ones(len(m))),
    "log odds": lambda m, _: cm.shifted(m),
}


def partitioned(games: Sequence[Mapping[str, Any]]) -> Rows:
    """The football boards with each method's chances.

    Args:
        games: The football boards.
    """
    out = []
    for g in games:
        got = {k: f(g["mids"], spread_weights(g)) for k, f in METHODS.items()}
        out.append(dict(g) | {"chance": {"raw": np.asarray(g["mids"])} | got})
    return out


def partitions(games: Sequence[Mapping[str, Any]]) -> Rows:
    """Each projection of a football board against the midpoints and against dividing.

    Args:
        games: The football boards.
    """
    rows, out = partitioned(games), []
    wide = [r for r in rows if abs(sum(r["mids"]) - 1) >= 0.02 - EPS]
    for when in ("pre", "closing"):
        for name, group in (("all", rows), ("off by 2c or more", wide)):
            mine = [r for r in group if r["when"] == when]
            for method in METHODS:
                for against in ("raw", "divide"):
                    got = paired(mine, method, against) if method != against else None
                    if got:
                        out.append({"kind": "partition", "when": when, "group": name,
                                    "method": method, "against": against} | got)  # fmt: skip
    return out


def summary(trades: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """The profit of a rule's trades, with a standard error clustered by event.

    Args:
        trades: Each trade, with its ``event``.

    Returns:
        The trades, the mean edge, cost and profit, and the profit's error and t-statistic.
        ``sized`` is the mean profit with each trade weighted by its edge. ``short`` is how many
        standard errors the profit fell below the edge that the rule expected.
    """
    if not trades:
        return {"trades": 0}
    got = clustered_mean([t["profit"] for t in trades], [t["event"] for t in trades])
    edge, cost, profit = (np.array([t[k] for t in trades]) for k in ("edge", "cost", "profit"))
    return {"trades": len(trades), "events": got["clusters"], "edge": float(edge.mean()),
            "cost": float(cost.mean()), "profit": got["mean"], "se": got["se"], "t": got["t"],
            "short": (float(edge.mean()) - got["mean"]) / got["se"],
            "sized": float((edge * profit).sum() / edge.sum())}  # fmt: skip


RULES = {"single": cm.singles, "vertical": cm.verticals}


def taken(rows: Sequence[Mapping[str, Any]], fair: str, shape: str, gap: float) -> Rows:
    """The trades of one rule, once a contract, in time order.

    Args:
        rows: The macro boards from :func:`chances`, one a day for each event.
        fair: The method whose chance is the fair value.
        shape: A key of :data:`RULES`.
        gap: The least edge after fees.

    Returns:
        The trades, each with its ``event`` and its ``family``. ``standing`` is whether its price
        could still be had an hour later, and ``age`` the seconds since its oldest quote's candle.
    """
    seen: set[tuple] = set()
    out: Rows = []
    for r in sorted(rows, key=lambda r: r["at"]):
        if fair not in r["chance"] or r["lead"] == 0:
            continue
        now = list(zip(r["bids"], r["asks"], strict=True))
        for t in RULES[shape](r["chance"][fair], r["bids"], r["asks"], r["paid"], gap, fee):
            keys = {(r["event"], r["keep"][i]) for i, _ in t["legs"]}
            if not keys & seen:
                seen |= keys
                out.append(t | {"event": r["event"], "family": r["family"],
                                "standing": cm.standing(t, now, r["next"]),
                                "age": max(r["ages"][i] for i, _ in t["legs"])})  # fmt: skip
    return out


def trading(priced: Sequence[Mapping[str, Any]]) -> Rows:
    """The taker rules on the macro ladders, one decision a day, one purchase of each contract.

    Args:
        priced: The macro boards of every day, from :func:`chances`.
    """
    out = []
    for fair in ("coherent", "curve", "blend"):
        for shape in RULES:
            for gap in GAPS:
                found = taken(priced, fair, shape, gap)
                line = {"kind": "trade", "fair": fair, "shape": shape, "gap": gap}
                out.append(line | {"group": "all"} | summary(found))
                late = [t for t in found if t["standing"]]
                out.append(line | {"group": "an hour later"} | summary(late))
                fresh = [t for t in found if t["age"] <= HOUR]
                out.append(line | {"group": "quoted within the hour"} | summary(fresh))
                out += [line | {"group": f} | summary(mine)
                        for f, mine in by(found, "family").items()]  # fmt: skip
    return out


def football_trading(games: Sequence[Mapping[str, Any]]) -> Rows:
    """The single-contract rule on football boards at the decision, for each projection.

    Args:
        games: The football boards.
    """
    rows, out = [r for r in partitioned(games) if r["when"] == "pre"], []
    for fair in METHODS:
        for gap in (0.0, *GAPS):
            found = [
                t | {"event": r["event"]}
                for r in rows
                for t in cm.singles(r["chance"][fair], r["bids"], r["asks"], r["paid"], gap, fee)
            ]
            out.append({"kind": "football trade", "fair": fair, "gap": gap}
                       | summary(found))  # fmt: skip
    return out
