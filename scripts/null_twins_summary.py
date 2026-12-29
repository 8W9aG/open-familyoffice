"""Summaries of the null twins' arms (#4823).

``null_twins_study.py`` runs the arms and writes these. Nothing here reads a file.
"""

from __future__ import annotations

import statistics
import sys
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import null_twins_model as model  # noqa: E402  (a script beside this one)

KS = (5, 10, 20)  # the sizes of the pools of the study on #2268

Row = Mapping[str, Any]


def spread(values: Sequence[float]) -> dict[str, float]:
    """The mean of one number a seed, with its spread.

    Args:
        values: The number for each seed, at least 2.

    Returns:
        The mean, the standard deviation, the largest, and the share of seeds above 0.
    """
    return {"mean": statistics.fmean(values), "sd": statistics.stdev(values), "max": max(values),
            "any": sum(v > 0 for v in values) / len(values)}  # fmt: skip


def admitted(rows: Sequence[Row]) -> dict[str, Any]:
    """The nulls that the climbs of one cap admitted.

    Args:
        rows: The climbs, one a seed.

    Returns:
        The members and nulls of a climb, the nulls' share of all the members, and for each step
        the climbs that chose a member there and those that chose a null.
    """
    nulls = [[model.is_null(m) for m in r["members"]] for r in rows]
    deepest = max(len(n) for n in nulls)
    total = sum(len(n) for n in nulls)
    return {"seeds": len(rows), "members": spread([len(n) for n in nulls]),
            "nulls": spread([sum(n) for n in nulls]),
            "share": sum(sum(n) for n in nulls) / total if total else 0.0,
            "able at the first step": [statistics.fmean(r["able"][0][k] for r in rows)
                                       for k in (0, 1)],
            "steps": [[sum(len(n) > k for n in nulls), sum(n[k] for n in nulls if len(n) > k)]
                      for k in range(deepest)]}  # fmt: skip


def counted(rows: Sequence[Row]) -> dict[str, Any]:
    """The decoys at each step of the real climb of one cap.

    Args:
        rows: The seeds' rows.

    Returns:
        The real climb's members, and for each step the decoys that pass and that beat its choice.
    """
    steps = range(len(rows[0]["steps"]))
    return {"seeds": len(rows), "members": rows[0]["members"],
            "steps": [{"scored": rows[0]["steps"][k]["scored"], "real able": rows[0]["able"][k][1],
                       **{key: spread([r["steps"][k][key] for r in rows])
                          for key in ("pass", "beat")}} for k in steps]}  # fmt: skip


def shares(rows: Sequence[Row]) -> dict[str, Any]:
    """The null share of each rule's pools, over the dates of each seed.

    Args:
        rows: The rows, one a seed and date.

    Returns:
        The share among the candidates, and for each rule and size its spread over the seeds.
    """
    seeds = sorted({r["seed"] for r in rows})
    by = {s: [r for r in rows if r["seed"] == s] for s in seeds}

    def share(rule: str, k: int) -> list[float]:
        """Each seed's null share of a rule's members.

        Args:
            rule: The rule.
            k: The pool's size.

        Returns:
            One share a seed.
        """
        return [sum(sum(r[rule][:k]) for r in rs) / sum(len(r[rule][:k]) for r in rs)
                for rs in by.values()]  # fmt: skip

    return {"seeds": len(seeds), "dates": len({r["date"] for r in rows}),
            "candidates": spread([sum(r["nulls"] for r in rs) / sum(r["candidates"] for r in rs)
                                  for rs in by.values()]),
            **{rule: {str(k): spread(share(rule, k)) for k in KS}
               for rule in ("strongest", "offsetting")}}  # fmt: skip
