"""The evaluation unit: how a strategy or a portfolio performed, and how far to trust it (#6).

The harness (#87) makes an :class:`Evaluation` for a unit. The store keeps each one,
append-only, beside the unit's ledger (:meth:`open_familyoffice.store.store.Store.evaluate`).

This module fixes only the record's shape. The metrics and their errors come from #8, and
the trial count from the ledger (#7). The rules that turn the checks into a verdict come
from #12.

A record converts to and from a JSON-ready mapping with :meth:`Evaluation.to_dict` and
:meth:`Evaluation.from_dict`. The second refuses a malformed record with an
:class:`EvaluationError`.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

from open_familyoffice.units import ID

KINDS = ("strategies", "portfolios")  # the units that can be evaluated
PROMOTED = "paper trade"  # the best verdict: a unit with it is paper traded and gets a paper
REFERENCE = "reference"  # a passive strategy's: it claims no edge, so it is no trial (#3933)
VERDICTS = ("rejected", "candidate", PROMOTED, REFERENCE)  # the verdicts of #12, and #3933's


class EvaluationError(ValueError):
    """An evaluation record is malformed: a missing field, or a value of the wrong kind."""


@dataclass(frozen=True)
class Estimate:
    """A metric's value, and its standard error, or None where no error is known."""

    value: float
    se: float | None = None


WARNING = (
    "a warning that doesn't change the verdict"  # starts the reason of a check that only warns
)


@dataclass(frozen=True)
class Check:
    """One check of the evaluation: whether the unit passed it, and why."""

    name: str
    passed: bool
    reason: str


@dataclass(frozen=True)
class Evaluation:
    """The record of one evaluation of a strategy or a portfolio.

    Attributes:
        kind: One of :data:`KINDS`.
        unit: The unit's id.
        at: When the evaluation was made, as an ISO 8601 time.
        start: The first time of the returns that it covers, as an ISO 8601 time.
        end: The last time of those returns, not before ``start``.
        trials: The number of trials behind the unit, from the ledger (#7), at least 1.
        metrics: Each metric's estimate, by name.
        checks: Each check, in the order that the harness ran them.
        verdict: One of :data:`VERDICTS`.
        series: Each period's end time, its return net of costs, and the benchmark's return,
            in time order. The tearsheet draws them (#236). Records before #236 have none.
        fingerprint: The SHA-256 of the strategy as it ran (``backtests.fingerprint``), so a
            change to it is evaluated again (#876). None for a portfolio and for records
            before #876.
        bills: Each period's bill return, on the rows of ``series``, so that a Sharpe ratio
            shown is over the risk-free rate (#1348). Records before #1348 have none.
        members: Each held strategy's returns when it runs alone on the portfolio's times, by
            its id, on the rows of ``series``, so that the tearsheet draws each one beside the
            portfolio (#1351). A strategy's record and records before #1351 have none.
        weights: Each held strategy's mean weight over the run, by its id (#1519). A rule
            such as ``hrp`` sets the weights again at each rebalance, so the mean is what
            the tearsheet shows. A strategy's record and records before #1519 have none.
        trades: Each spell in the market as its first and last row of ``series``, in time
            order (#2757). A spell starts in a period that holds a position after a flat
            one, and ends in the last period before the unit is flat again. The tearsheet
            marks them on the equity chart. A portfolio's record and records before #2757
            have none.
        exposures: Each period's gross exposure, Σ|w|, or a bet's stake over the bankroll,
            on the rows of ``series``. The climb reads it as the capital that the unit used
            (#3483). Records before #3483 have none.
    """

    kind: str
    unit: str
    at: str
    start: str
    end: str
    trials: int
    metrics: dict[str, Estimate]
    checks: tuple[Check, ...]
    verdict: str
    series: tuple[tuple[str, float, float], ...] = ()
    fingerprint: str | None = None
    bills: tuple[float, ...] = ()
    members: dict[str, tuple[float, ...]] = field(default_factory=dict)
    weights: dict[str, float] = field(default_factory=dict)
    trades: tuple[tuple[int, int], ...] = ()
    exposures: tuple[float, ...] = ()

    def to_dict(self) -> dict[str, Any]:
        """The record as a mapping that ``json.dumps`` can write.

        Returns:
            The mapping, which :meth:`from_dict` reads back.

        Examples:
            >>> e = Evaluation("strategies", "s", "2026-01-02T00:00:00+00:00",
            ...                "2025-01-01T00:00:00+00:00", "2025-12-31T00:00:00+00:00",
            ...                3, {"sharpe": Estimate(0.8, 0.3)}, (), "candidate")
            >>> Evaluation.from_dict(e.to_dict()) == e
            True
        """
        record = {
            "kind": self.kind,
            "unit": self.unit,
            "at": self.at,
            "start": self.start,
            "end": self.end,
            "trials": self.trials,
            "metrics": {
                k: {
                    "value": INF if k in UNBOUNDED and m.value == math.inf else m.value,
                    "se": m.se,
                }
                for k, m in self.metrics.items()
            },
            "checks": [
                {"name": c.name, "passed": c.passed, "reason": c.reason} for c in self.checks
            ],  # fmt: skip
            "verdict": self.verdict,
        }
        if self.series:  # a record with no series keeps the format it had before #236
            record["series"] = [list(row) for row in self.series]
        if self.fingerprint is not None:  # and one with no fingerprint, before #876
            record["fingerprint"] = self.fingerprint
        if self.bills:  # and one with no bills, before #1348
            record["bills"] = list(self.bills)
        if self.members:  # and one with no members, before #1351
            record["members"] = {k: list(v) for k, v in self.members.items()}
        if self.weights:  # and one with no weights, before #1519
            record["weights"] = dict(self.weights)
        if self.trades:  # and one with no trades, before #2757
            record["trades"] = [list(t) for t in self.trades]
        if self.exposures:  # and one with no exposures, before #3483
            record[EXPOSURES] = list(self.exposures)
        return record

    @classmethod
    def from_dict(cls, data: Any) -> Evaluation:
        """Read a record that :meth:`to_dict` wrote, after a check of each field.

        Args:
            data: The mapping.

        Returns:
            The evaluation.

        Raises:
            EvaluationError: A field is missing, unknown or of the wrong kind, a time
                isn't ISO 8601, the period ends before it starts, a number isn't finite,
                an error is negative, or the trial count is below 1.
        """
        # The record's own fields first: whose it is and what it decided.
        optional = OPTIONAL & frozenset(data) if isinstance(data, dict) else set()
        f = _mapping(data, "the record", FIELDS | optional)
        if f["kind"] not in KINDS:
            raise EvaluationError(f"kind {f['kind']!r} is not one of {', '.join(KINDS)}")
        if f["verdict"] not in VERDICTS:
            raise EvaluationError(f"verdict {f['verdict']!r} is not one of {', '.join(VERDICTS)}")
        # The unit's id names its file in the store, so it must be a registry id.
        if not isinstance(f["unit"], str) or not ID.fullmatch(f["unit"]):
            raise EvaluationError(f"unit {f['unit']!r} is not a registry id")
        # The times are kept in UTC, so that the period's ends compare as strings.
        at, start, end = (_time(f[name], name) for name in ("at", "start", "end"))
        if end < start:
            raise EvaluationError(f"the period ends ({f['end']}) before it starts ({f['start']})")
        # DSR and the multiple-testing corrections divide by the trial count (#7).
        trials = f["trials"]
        if isinstance(trials, bool) or not isinstance(trials, int) or trials < 1:
            raise EvaluationError(f"trials {trials!r} is not a whole number of at least 1")
        if not isinstance(f["metrics"], dict):
            raise EvaluationError("metrics is not a mapping of names to estimates")
        if not isinstance(f["checks"], list):
            raise EvaluationError("checks is not a list")
        # Then each metric and each check, which say why.
        metrics = {str(k): _estimate(v, str(k)) for k, v in f["metrics"].items()}
        checks = tuple(_check(c) for c in f["checks"])
        series = _series(f.get("series", []), start, end)
        fingerprint = f.get("fingerprint")
        if fingerprint is not None and not re.fullmatch(r"[0-9a-f]{64}", str(fingerprint)):
            raise EvaluationError(f"fingerprint {fingerprint!r} is not a SHA-256 in hex")
        bills = _column(f.get("bills", []), len(series), "bills", "a bill return")
        members = _members(f.get("members", {}), len(series))
        weights = _weights(f.get("weights", {}))
        trades = _trades(f.get("trades", []), len(series))
        return cls(f["kind"], f["unit"], at, start, end, trials, metrics, checks, f["verdict"],
                   series, fingerprint, bills, members, weights, trades,
                   _column(f.get(EXPOSURES, []), len(series), EXPOSURES,
                           "an exposure"))  # fmt: skip


def _column(value: Any, rows: int, name: str, item: str) -> tuple[float, ...]:
    """``value`` as a record's number for each row of its series, after a check.

    The bill returns (#1348) and the exposures (#3483) are such columns.

    Args:
        value: The field's value: a list of numbers, or empty.
        rows: The series' rows, which the column must match one for one.
        name: The field's name, for the error.
        item: What one number is, for the error.

    Returns:
        The numbers, or none.

    Raises:
        EvaluationError: It isn't a list, a number isn't finite, or it has another length.
    """
    if not isinstance(value, list):
        raise EvaluationError(f"{name} is not a list")
    if value and len(value) != rows:
        raise EvaluationError(f"{name} has {len(value)} rows, and the series {rows}")
    return tuple(_number(x, item) for x in value)


def _members(value: Any, rows: int) -> dict[str, tuple[float, ...]]:
    """``value`` as a portfolio record's members' returns, after a check (#1351).

    Args:
        value: The field's value: a mapping of strategy ids to lists of numbers.
        rows: The series' rows, which each member's returns must match one for one.

    Returns:
        Each member's returns, by its id, or none.

    Raises:
        EvaluationError: It isn't such a mapping, an id isn't a registry id, a number isn't
            finite, or a member has another length.
    """
    if not isinstance(value, dict):
        raise EvaluationError("members is not a mapping of strategy ids to returns")
    out = {}
    for sid, returns in value.items():
        if not isinstance(sid, str) or not ID.fullmatch(sid):
            raise EvaluationError(f"member {sid!r} is not a registry id")
        if not isinstance(returns, list) or len(returns) != rows:
            raise EvaluationError(f"member {sid} doesn't have one return for each of {rows} rows")
        out[sid] = tuple(_number(x, f"a return of member {sid}") for x in returns)
    return out


def _weights(value: Any) -> dict[str, float]:
    """``value`` as a portfolio record's mean weights, after a check (#1519).

    Args:
        value: The field's value: a mapping of strategy ids to numbers.

    Returns:
        Each strategy's mean weight, by its id, or none.

    Raises:
        EvaluationError: It isn't a mapping, an id isn't a registry id, or a weight isn't
            a finite number.
    """
    if not isinstance(value, dict):
        raise EvaluationError("weights is not a mapping of strategy ids to weights")
    for sid in value:
        if not isinstance(sid, str) or not ID.fullmatch(sid):
            raise EvaluationError(f"weight of {sid!r}: not a registry id")
    return {sid: _number(w, f"the weight of {sid}") for sid, w in value.items()}


def _trades(value: Any, rows: int) -> tuple[tuple[int, int], ...]:
    """``value`` as a record's spells in the market, after a check (#2757).

    Args:
        value: The field's value: a list of [first row, last row], or empty.
        rows: The number of the series' rows, which each spell must be inside.

    Returns:
        Each spell's first and last row, or none.

    Raises:
        EvaluationError: A spell isn't two whole numbers, it ends before it starts, it is
            outside the series, or no flat row comes between it and the spell before it.
    """
    if not isinstance(value, list):
        raise EvaluationError("trades is not a list of [first row, last row]")
    spells, after = [], 0
    for spell in value:
        if (not isinstance(spell, list) or len(spell) != 2
                or any(isinstance(i, bool) or not isinstance(i, int) for i in spell)):  # fmt: skip
            raise EvaluationError(f"trade {spell!r} is not [first row, last row]")
        first, last = spell
        if first < after or last < first or last >= rows:
            raise EvaluationError(f"trade {spell!r} is not in order inside the {rows} rows")
        spells.append((first, last))
        after = last + 2  # a flat row between: two spells that touch are one
    return tuple(spells)


def _series(value: Any, start: str, end: str) -> tuple[tuple[str, float, float], ...]:
    """``value`` as a record's series, after a check of each row.

    Args:
        value: The field's value: a list of [time, return, benchmark return].
        start: The record's first time, in UTC.
        end: The record's last time, in UTC.

    Returns:
        The series.

    Raises:
        EvaluationError: It isn't a list of such rows, a number isn't finite, or the times
            aren't increasing inside the record's period.
    """
    if not isinstance(value, list):
        raise EvaluationError("series is not a list")
    rows = []
    for row in value:
        if not isinstance(row, list) or len(row) != 3:
            raise EvaluationError(f"series row {row!r} is not [time, return, benchmark]")
        time = _time(row[0], "a series time")
        numbers = [_number(x, "a series return") for x in row[1:]]
        rows.append((time, numbers[0], numbers[1]))
    times = [r[0] for r in rows]
    if times != sorted(set(times)) or (times and (times[0] < start or times[-1] > end)):
        raise EvaluationError("the series' times aren't increasing inside the period")
    return tuple(rows)


FIELDS = frozenset(("kind", "unit", "at", "start", "end", "trials", "metrics", "checks",
                    "verdict"))  # fmt: skip
EXPOSURES = "exposures"  # the key of each period's gross exposure, on the series' rows (#3483)
OPTIONAL = frozenset(
    ("series", "fingerprint", "bills", "members", "weights", "trades", EXPOSURES)
)  # fields that older records lack
# Liquidity metrics that can be positive infinity when a held ticker has zero average volume.
UNBOUNDED = frozenset(("max share of daily volume", "days to exit"))
INF = "inf"  # RFC 8259 JSON text for positive infinity on an UNBOUNDED metric


def _mapping(data: Any, what: str, fields: frozenset[str]) -> dict[str, Any]:
    """``data``, after a check that it is a mapping with exactly ``fields``.

    Args:
        data: The value.
        what: What it is, for the error.
        fields: The fields that it must have, and the only ones it may have.

    Returns:
        The mapping.

    Raises:
        EvaluationError: It isn't a mapping, lacks a field, or has an unknown one.
    """
    if not isinstance(data, dict):
        raise EvaluationError(f"{what} is not a mapping")
    missing, unknown = fields - set(data), set(data) - fields
    if missing:
        raise EvaluationError(f"{what} is missing {', '.join(sorted(missing))}")
    if unknown:
        raise EvaluationError(f"{what} has unknown {', '.join(sorted(unknown))}")
    return data


def _time(value: Any, name: str) -> str:
    """``value``, after a check that it is an ISO 8601 time with a time zone.

    Args:
        value: The value.
        name: The field's name, for the error.

    Returns:
        The time in UTC, so that two times compare as strings.

    Raises:
        EvaluationError: It isn't an ISO 8601 time with a time zone.
    """
    try:
        t = datetime.fromisoformat(value)
    except (TypeError, ValueError):
        raise EvaluationError(f"{name} {value!r} is not an ISO 8601 time") from None
    if t.tzinfo is None:
        raise EvaluationError(f"{name} {value!r} has no time zone")
    return t.astimezone(UTC).isoformat()


def _number(value: Any, what: str) -> float:
    """``value`` as a finite number.

    Args:
        value: The value.
        what: What it is, for the error.

    Returns:
        The number.

    Raises:
        EvaluationError: It isn't a finite number.
    """
    if isinstance(value, bool) or not isinstance(value, int | float) or not math.isfinite(value):
        raise EvaluationError(f"{what} {value!r} is not a finite number")
    return float(value)


def _estimate(data: Any, name: str) -> Estimate:
    """Read one metric's estimate.

    Args:
        data: The mapping, with ``value`` and ``se``.
        name: The metric's name, for the error.

    Returns:
        The estimate.

    Raises:
        EvaluationError: A field is wrong, or the error is negative.
    """
    e = _mapping(data, f"metric {name}", frozenset(("value", "se")))
    se = None if e["se"] is None else _number(e["se"], f"the error of {name}")
    if se is not None and se < 0:
        raise EvaluationError(f"the error of {name} is negative: {se}")
    value = e["value"]
    if name in UNBOUNDED and value in (math.inf, INF):
        return Estimate(math.inf, se)
    return Estimate(_number(value, f"the value of {name}"), se)


def _check(data: Any) -> Check:
    """Read one check.

    Args:
        data: The mapping, with ``name``, ``passed`` and ``reason``.

    Returns:
        The check.

    Raises:
        EvaluationError: A field is missing or of the wrong kind.
    """
    c = _mapping(data, "a check", frozenset(("name", "passed", "reason")))
    if not isinstance(c["name"], str) or not isinstance(c["reason"], str):
        raise EvaluationError(f"the check {c['name']!r} needs a name and a reason as text")
    if not isinstance(c["passed"], bool):
        raise EvaluationError(
            f"the check {c['name']!r} has passed {c['passed']!r}, not true or false"
        )
    return Check(c["name"], c["passed"], c["reason"])
