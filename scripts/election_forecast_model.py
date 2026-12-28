"""A transparent poll-based model of US Senate and governor races, for the paper of #4622.

It keeps three parts of Nate Silver's design, each in its simplest form:

- a poll average, weighted by recency and sample size, with one poll a pollster;
- "simple fundamentals": the state's last presidential margin and the generic ballot;
- an error that shrinks as polls accumulate, with a part that all races of a cycle share.

Every margin is the Republican's less the strongest other candidate's, in points.
"""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Any

import numpy as np
from scipy.optimize import minimize
from scipy.stats import norm

HALF_LIFE = 14.0  # days, fixed before any fit
FULL_SAMPLE = 600.0  # the sample size with weight 1
MOST_SAMPLE = 1500.0  # a larger sample counts as this size
TWO_WAY = 75.0  # percent: the least share of the vote that the two candidates may take
FLOOR = 0.5  # points: the least error that the fit may use


@dataclass(frozen=True)
class Poll:
    """One poll of one race.

    Attributes:
        pollster: The polling firm.
        age: The days from the poll to the decision.
        size: The sample size.
        margin: The Republican's lead in points.
    """

    pollster: str
    age: float
    size: float
    margin: float


@dataclass(frozen=True)
class Race:
    """One race at one decision time.

    Attributes:
        cycle: The election's year.
        office: ``senate`` or ``governor``.
        state: The postal code, with "-S" for a special election before 2026.
        polls: The effective number of polls.
        average: The poll average.
        lean: The state's last presidential margin less the country's.
        national: The generic ballot's average.
        actual: The certified margin, or None when it isn't used.
        won: Whether the Republican won.
    """

    cycle: int
    office: str
    state: str
    polls: float
    average: float
    lean: float
    national: float
    actual: float | None
    won: int


@dataclass(frozen=True)
class Fit:
    """The model's fitted parameters.

    Attributes:
        lean: The weight of the state's lean, by office.
        national: The weight of the generic ballot, by office.
        prior_polls: The polls that the fundamentals are worth.
        base: The error, in points, that no number of polls removes.
        sparse: The error of one poll.
        shared: The standard deviation of the error that a cycle's races share.
    """

    lean: Mapping[str, float]
    national: Mapping[str, float]
    prior_polls: float
    base: float
    sparse: float
    shared: float


def average(polls: Sequence[Poll]) -> tuple[float, float]:
    """The weighted average of the polls, with only the newest poll of each pollster.

    Args:
        polls: The polls, at least one.

    Returns:
        The average margin, and the sum of the weights as the effective number of polls.
    """
    newest: dict[str, list[Poll]] = {}
    for poll in polls:
        held = newest.get(poll.pollster)
        if held is None or poll.age < held[0].age:
            newest[poll.pollster] = [poll]
        elif poll.age == held[0].age:
            held.append(poll)
    total = weighted = 0.0
    for same in newest.values():
        size = min(np.mean([p.size for p in same]), MOST_SAMPLE)
        weight = 0.5 ** (same[0].age / HALF_LIFE) * math.sqrt(size / FULL_SAMPLE)
        total += weight
        weighted += weight * float(np.mean([p.margin for p in same]))
    return weighted / total, total


def forecast(fit: Fit, race: Race) -> tuple[float, float]:
    """The race's expected margin and the standard deviation of its error.

    Args:
        fit: The parameters.
        race: The race.

    Returns:
        The margin and the error, in points.
    """
    base = fit.lean[race.office] * race.lean + fit.national[race.office] * race.national
    weight = race.polls / (race.polls + fit.prior_polls)
    return (weight * race.average + (1 - weight) * base,
            math.sqrt(fit.base**2 + fit.sparse**2 / (race.polls + fit.prior_polls)))  # fmt: skip


def chance(fit: Fit, race: Race) -> float:
    """The Republican's chance to win the race.

    Args:
        fit: The parameters.
        race: The race.
    """
    margin, error = forecast(fit, race)
    return float(norm.cdf(margin / error))


def train(races: Sequence[Race]) -> Fit:
    """Fit the parameters to past races.

    The fundamentals' weights are a least-squares fit for each office, with no intercept, so
    that the model favours neither party. The other parameters maximise the normal likelihood
    of the certified margins.

    Args:
        races: The past races, each with its certified margin.

    Returns:
        The parameters.
    """
    lean, national = {}, {}
    for office in sorted({r.office for r in races}):
        rows = [r for r in races if r.office == office]
        known = np.array([[r.lean, r.national] for r in rows])
        final = np.array([r.actual for r in rows], dtype=float)
        found, *_ = np.linalg.lstsq(known, final, rcond=None)
        lean[office], national[office] = float(found[0]), float(found[1])

    def build(x: np.ndarray) -> Fit:
        """The parameters at one point of the search.

        Args:
            x: The logarithms of the last three parameters.
        """
        k, s, t = np.exp(np.clip(x, -6, 6))
        return Fit(lean, national, float(k), max(FLOOR, float(s)), float(t), 0.0)

    actual = np.array([r.actual for r in races], dtype=float)

    def loss(x: np.ndarray) -> float:
        """The mean negative log likelihood.

        Args:
            x: The logarithms of the last three parameters.
        """
        fit = build(x)
        got = np.array([forecast(fit, r) for r in races])
        return float(-norm.logpdf(actual, got[:, 0], got[:, 1]).mean())

    best = min((minimize(loss, np.log(start), method="Nelder-Mead") for start in
                ((0.5, 4.0, 4.0), (3.0, 5.0, 8.0))), key=lambda r: r.fun)  # fmt: skip
    fit = build(best.x)
    return replace(fit, shared=_shared(fit, races))


def _shared(fit: Fit, races: Sequence[Race]) -> float:
    """The standard deviation of the error that all races of a cycle share.

    It is the variance over cycles of the mean error, less what the races' own errors explain.

    Args:
        fit: The other parameters.
        races: The past races.
    """
    errors: dict[int, list[float]] = defaultdict(list)
    for race in races:
        errors[race.cycle].append(float(race.actual or 0.0) - forecast(fit, race)[0])
    many = [e for e in errors.values() if len(e) > 1]
    between = float(np.var([np.mean(e) for e in many], ddof=1)) if len(many) > 1 else 0.0
    within = float(np.mean([np.var(e, ddof=1) / len(e) for e in many])) if many else 0.0
    return math.sqrt(max(0.0, between - within))


def past_races(rows: Sequence[Mapping[str, str]], lead: int) -> list[Race]:
    """The even-year races of FiveThirtyEight's poll file, as seen ``lead`` days before.

    A race needs a Republican and a nonpartisan poll by then. It also needs the state's last
    presidential result in the file, and a generic-ballot poll by then. A special election is a
    race of its own, and its state ends with "-S".

    The margin between the file's two candidates doesn't decide every race, so two kinds are
    left out. One is a race that went to a runoff. In the other, the two took less than
    :data:`TWO_WAY` percent of the vote, as when an independent won in Maine.

    Args:
        rows: The rows of ``raw_polls.csv``.
        lead: The days before the election.
    """
    president: dict[tuple[int, str], float] = {}
    generic: dict[int, list[Poll]] = defaultdict(list)
    found: dict[tuple[int, str, str], list[Poll]] = defaultdict(list)
    actual: dict[tuple[int, str, str], float] = {}
    offices = {"Sen-G": "senate", "Gov-G": "governor"}
    # A race's name is such as "2018_Sen-GS_MN": G is the general election, S a special one, and
    # R a runoff.
    runoffs = {(r["cycle"], r["location"]) for r in rows if r["race"].split("_")[1][-1] == "R"}
    for row in rows:
        parties = (row["cand1_party"], row["cand2_party"])
        if parties.count("REP") != 1:
            continue
        sign = 1 if parties[0] == "REP" else -1
        cycle, state, kind = int(row["cycle"]), row["location"], row["type_simple"]
        final = sign * (float(row["cand1_actual"]) - float(row["cand2_actual"]))
        if kind == "Pres-G":
            president[cycle, state] = final
        age = float(row["time_to_election"]) - lead
        if age < 0 or row["partisan"] not in ("", "NA"):
            continue
        size = row["samplesize"]
        poll = Poll(row["pollster"], age, FULL_SAMPLE if size in ("", "NA") else float(size),
                    sign * (float(row["cand1_pct"]) - float(row["cand2_pct"])))  # fmt: skip
        if kind == "House-G-US":
            generic[cycle].append(poll)
        elif kind in offices and cycle % 2 == 0:
            both = float(row["cand1_actual"]) + float(row["cand2_actual"])
            if both < TWO_WAY or (row["cycle"], state) in runoffs:
                continue
            special = "-S" if row["race"].split("_")[1].endswith("GS") else ""
            key = (cycle, offices[kind], state + special)
            found[key].append(poll)
            actual[key] = final
    return _join(found, actual, president, generic)


def _join(
    found: Mapping[tuple[int, str, str], Sequence[Poll]],
    actual: Mapping[tuple[int, str, str], float],
    president: Mapping[tuple[int, str], float],
    generic: Mapping[int, Sequence[Poll]],
) -> list[Race]:
    """Join each race's polls with its state's lean and its cycle's generic ballot.

    Args:
        found: The polls by (cycle, office, state).
        actual: The certified margins, by the same key.
        president: The presidential margins by (cycle, state), with "US" for the country.
        generic: The generic-ballot polls by cycle.

    Returns:
        The races that have all of these, in order.
    """
    out = []
    for (cycle, office, state), polls in sorted(found.items()):
        last, place = cycle - (4 if cycle % 4 == 0 else 2), state.removesuffix("-S")
        if (
            (last, place) not in president
            or (last, "US") not in president
            or not generic.get(cycle)
        ):
            continue
        mean, count = average(polls)
        final = actual[cycle, office, state]
        out.append(Race(cycle, office, state, count, mean,
                        president[last, place] - president[last, "US"],
                        average(generic[cycle])[0], final, int(final > 0)))  # fmt: skip
    return out


def _entered(row: Mapping[str, str]) -> datetime:
    """When the Times entered a poll, with no zone: the file gives New York's clock.

    Args:
        row: The poll's row.
    """
    return datetime.strptime(row["created_at"], "%m/%d/%y %H:%M")  # noqa: DTZ007


def live_polls(rows: Sequence[Mapping[str, str]], at: datetime) -> dict[str, list[Poll]]:
    """The nonpartisan 2026 general-election polls that the Times had entered by ``at``.

    Before a primary, a pollster can test pairs that never met. So a race keeps only the pair
    of candidates that its polls of the last 60 days before ``at`` tested most.

    Args:
        rows: The rows of one Times poll file.
        at: The decision time, New York's clock, with no zone.

    Returns:
        The polls by state. "US" holds the generic ballot of the House file.
    """
    questions: dict[str, list[Mapping[str, str]]] = defaultdict(list)
    for row in rows:
        partisan = row["partisan"] or row["internal"] == "TRUE" or row["seat_number"]
        if (row["stage"], row["cycle"], bool(partisan)) != ("general", "2026", False):
            continue
        if _entered(row) < at:
            questions[row["question_id"]].append(row)
    asked: dict[str, list[tuple[tuple[str, str], Mapping[str, str], float, float]]] = \
        defaultdict(list)  # fmt: skip
    for answers in questions.values():
        named = [a for a in answers if a["party"] not in ("", "NONE") and a["pct"]]
        own = [a for a in named if a["party"] == "REP"]
        rest = [a for a in named if a["party"] != "REP"]
        if len(own) != 1 or not rest:
            continue  # no Republican, or two of them on one ballot
        other = max(rest, key=lambda a: float(a["pct"]))
        ended = datetime.strptime(own[0]["end_date"], "%m/%d/%y")  # noqa: DTZ007
        pair = (own[0]["candidate_name"], other["candidate_name"])
        asked[own[0]["state"]].append(
            (pair, own[0], (at - ended).total_seconds() / 86400,
             float(own[0]["pct"]) - float(other["pct"])))  # fmt: skip
    out = {}
    for state, polls in asked.items():
        count: dict[tuple[str, str], int] = defaultdict(int)
        for pair, _, age, _ in polls:
            count[pair] += age <= 60
        top = max(count, key=lambda p: (count[p], p))
        if not count[top]:
            continue
        order = {"lv": 0, "rv": 1}
        best: dict[str, int] = {}
        kept = [p for p in polls if p[0] == top]
        for _, row, _, _ in kept:
            rank = order.get(row["population"], 2)
            best[row["poll_id"]] = min(rank, best.get(row["poll_id"], 2))
        out[state] = [Poll(row["pollster"], age, float(row["sample_size"] or FULL_SAMPLE), margin)
                      for _, row, age, margin in kept
                      if order.get(row["population"], 2) == best[row["poll_id"]]]  # fmt: skip
    return out


def scores(chances: Sequence[float], won: Sequence[int]) -> dict[str, Any]:
    """The mean Brier score and the mean log score of the chances, both losses.

    Args:
        chances: The chances that the event happens.
        won: Whether it did.
    """
    p, y = np.clip(np.array(chances, dtype=float), 1e-6, 1 - 1e-6), np.array(won)
    return {"n": len(y), "brier": float(((np.array(chances) - y) ** 2).mean()),
            "log": float(-np.log(np.where(y == 1, p, 1 - p)).mean())}  # fmt: skip
