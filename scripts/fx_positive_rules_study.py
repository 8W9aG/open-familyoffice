"""Compute the results of the paper on the weekly currency portfolio (#4242).

The unit is ``fx-weekly-positive-rules-gold-value-invvol``. The study replays its committed
backtest on the harness, and stops if a day or the verdict's check differs. It then reads the
runs of ``scripts/fx_positive_rules_lab.py``, making any that the cache lacks. It writes
``results.jsonl`` in the paper's folder:

    uv run python scripts/fx_positive_rules_study.py

Every book but the registered one is a diagnostic, and none is a new trial.
"""

from __future__ import annotations

import json
import sys
from collections.abc import Mapping
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))

import fx_positive_rules_hindsight as fh  # noqa: E402
import fx_positive_rules_lab as fx  # noqa: E402
import fx_positive_rules_measures as fm  # noqa: E402

from open_familyoffice import units  # noqa: E402

OUT = fx.ROOT / "papers" / fx.UNIT / "results.jsonl"


def replayed(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> dict:
    """The replay's row, after the checks that the study's runs are the evaluator's.

    Args:
        found: The runs by task.
        committed: The committed record.

    Raises:
        SystemExit: A day, the verdict or the p-value of the excess check differs.
    """
    own = found["book", "top 3"]
    gap = fx.matches(own["run"]["times"], own["run"]["returns"], committed)
    reason = next(c["reason"] for c in committed["checks"] if c["name"].startswith("excess"))
    same = own["judged"]["verdict"] == committed["verdict"]
    if not same or f"{own['judged']['p']:.4f}" not in reason:
        raise SystemExit(f"the replay's verdict differs from the record's: {own['judged']}")
    return {"kind": "replay", "run": committed["run"], "periods": committed["periods"],
            "first": committed["start"][:10], "last": committed["end"][:10],
            "largest_gap": gap, "factors": committed["factors"]}  # fmt: skip


def rows(found: Mapping[tuple[str, ...], Any], committed: Mapping[str, Any]) -> list[dict]:
    """Every row of the results.

    Args:
        found: The runs by task.
        committed: The committed record.
    """
    out = [replayed(found, committed)]
    books = fm.book_rows(found)
    out += books + fm.fit_rows(books) + fm.scaled_rows(committed)
    out += fm.check_rows(found) + fm.span_rows(found, committed)
    out += fh.subset_rows(found) + fh.null_rows(found) + fh.yearly_rows(found)
    out += fm.versus_rows(found, committed) + fm.member_rows(found, committed)
    out += fm.fall_rows(found) + fm.trial_rows(committed, units.load().strategies)
    return out + fm.length_rows(out) + fm.path_rows(found, committed)


def main() -> None:  # pragma: no cover (the local store)
    """Make the runs that are missing, then write the rows."""
    got = rows(fx.runs(), fx.record())
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text("".join(json.dumps(r) + "\n" for r in got), encoding="utf-8")
    print(f"wrote {len(got)} rows to {OUT}")


if __name__ == "__main__":
    main()
