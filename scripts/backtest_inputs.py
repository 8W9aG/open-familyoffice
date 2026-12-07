"""A backtest's inputs on the Volume, and the comparison of a record with its rerun (#2003).

This machine can change a number with no crash (#1793). So a GitHub runner reruns each
record that a pull request adds or changes, and the two must agree
(``scripts/verify_backtests.py``). The rerun must read the same rows as the first run: a
provider can revise a series, and the Volume and the providers can differ. So
``scripts/backtest.py`` saves the rows that the harness read, and the settings of the run, in
one file on the private Volume. The record keeps the file's digest as ``inputs``. Raw data
never enters the repository.
"""

from __future__ import annotations

import gzip
import hashlib
import io
import json
import math
import sys
from collections.abc import Mapping, Sequence
from pathlib import PurePosixPath
from typing import Any

from open_familyoffice.units import Source

INPUTS = "inputs"  # the record's key for the digest of its inputs' file
FOLDER = PurePosixPath("backtest-inputs")  # the folder of the inputs' files on the Volume
# The largest relative difference that two runs' floats may have. numpy's BLAS chooses its
# kernels by the CPU, such as AVX2 on this machine and AVX-512 on many runners. So the last
# bits of a float can differ between machines. A record keeps 7 decimal places
# (backtests.DIGITS). So a difference below this can't change a stored digit. A bit flip
# below it can't change one either.
TOLERANCE = 1e-9
# NormalDist().cdf computes 0.5 * (1 + erf(x)), whose 1-ULP step near 0 is 5.55e-17.
# Two libm builds (ARM64 vs x86_64) can differ by that step on tiny DSR values.
# Allow this tiny absolute floor only when both values are non-zero.
ABS_TOLERANCE = 1e-15


def dump(records: Mapping[Source, Sequence[Mapping[str, Any]]], venue: str, regime: str) -> bytes:
    """The inputs of one run, as gzipped JSON with the same bytes each time.

    Args:
        records: Each series' stored lines, as the harness read them.
        venue: The cost model's venue key (``costs.VENUES``).
        regime: The tax regime's code.

    Returns:
        The file's bytes. The gzip header has no time, so the same inputs give the same digest.
    """
    series = [
        {"dataset": s.dataset, "symbol": s.symbol, "lines": list(lines)}
        for s, lines in sorted(records.items(), key=lambda kv: (kv[0].dataset, kv[0].symbol))
    ]
    text = json.dumps({"venue": venue, "regime": regime, "series": series}, sort_keys=True)
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode="wb", mtime=0) as f:
        f.write(text.encode("utf-8"))
    return out.getvalue()


def load(blob: bytes) -> tuple[dict[Source, list[dict[str, Any]]], str, str]:
    """The inputs of one run, from the bytes that :func:`dump` gave.

    Args:
        blob: The file's bytes.

    Returns:
        Each series' lines, the venue and the tax regime.
    """
    found = json.loads(gzip.decompress(blob))
    records = {Source(s["dataset"], s["symbol"]): s["lines"] for s in found["series"]}
    return records, found["venue"], found["regime"]


def digest(blob: bytes) -> str:
    """The SHA-256 digest of an inputs' file, as hex.

    Args:
        blob: The file's bytes.

    Returns:
        The digest.
    """
    return hashlib.sha256(blob).hexdigest()


def path(strategy: str, found: str) -> PurePosixPath:
    """Where the inputs' file of one run is on the Volume.

    Args:
        strategy: The strategy's id.
        found: The file's digest (:func:`digest`).

    Returns:
        The path, from the Volume's root.
    """
    return FOLDER / strategy / f"{found}.json.gz"


def differences(old: Any, new: Any, where: str = "", tolerance: float = TOLERANCE) -> list[str]:
    """Each place where a record and its rerun differ.

    Two floats agree when their relative difference is at most ``tolerance``, or when both
    are NaN, such as a cash benchmark's Sharpe ratio. Every other value (a verdict, a check, a
    fingerprint, a count) must be equal.

    Args:
        old: The committed record, or a part of it.
        new: The rerun's record, or the same part of it.
        where: The path of the part, for the message.
        tolerance: The largest relative difference of two floats.

    Returns:
        One line for each difference: the path, and the two values. Empty when they agree.
    """
    if isinstance(old, dict) and isinstance(new, dict):
        keys = sorted(set(old) | set(new))
        return [d for k in keys for d in _key(old, new, k, f"{where}/{k}", tolerance)]
    if isinstance(old, list) and isinstance(new, list):
        if len(old) != len(new):
            return [f"{where or '/'}: {len(old)} items, rerun {len(new)}"]
        return [d for i, (o, n) in enumerate(zip(old, new, strict=True))
                for d in differences(o, n, f"{where}/{i}", tolerance)]  # fmt: skip
    if _floats(old, new):
        abs_tol = ABS_TOLERANCE if (old != 0 and new != 0) else 0.0
        if math.isclose(old, new, rel_tol=tolerance, abs_tol=abs_tol):
            return []
    # NaN never equals NaN, so two NaNs need their own test (#2026).
    if _floats(old, new) and math.isnan(old) and math.isnan(new):
        return []
    if type(old) is type(new) and old == new:
        return []
    return [f"{where or '/'}: {old!r}, rerun {new!r}"]


def _key(old: Mapping[str, Any], new: Mapping[str, Any], k: str, where: str,
         tolerance: float) -> list[str]:  # fmt: skip
    """The differences at one key of two records.

    Args:
        old: The committed record's mapping.
        new: The rerun's mapping.
        k: The key.
        where: The key's path, for the message.
        tolerance: The largest relative difference of two floats.

    Returns:
        The lines of :func:`differences`, or one line when only one side has the key.
    """
    if k not in new:
        return [f"{where}: only in the committed record"]
    if k not in old:
        return [f"{where}: only in the rerun"]
    return differences(old[k], new[k], where, tolerance)


def _floats(old: Any, new: Any) -> bool:
    """Whether two values are both numbers, and at least one is a float.

    A JSON number such as ``1.0`` can come back as the int ``1``, so an int and a float are
    compared as numbers. A bool is not a number here.

    Args:
        old: One value.
        new: The other value.

    Returns:
        True when the tolerance applies to them.
    """
    numbers = all(isinstance(v, int | float) and not isinstance(v, bool) for v in (old, new))
    return numbers and (isinstance(old, float) or isinstance(new, float))


def saved_inputs(kept: Mapping[str, Any], data: Mapping[Any, Sequence[Any]], venue: str,
                 regime: str, volume: Any) -> dict[str, Any]:  # fmt: skip
    """Save a run's inputs on the Volume, and give the record their digest (#2003).

    A GitHub runner reruns the record from these inputs (``scripts/verify_backtests.py``).
    So a fault on this machine can't change a stored result unseen (#1793).

    Args:
        kept: The run's record (:func:`record`).
        data: The rows that the harness read, keyed by source.
        venue: The cost model's venue key.
        regime: The tax regime's code.
        volume: The Volume, or None when this machine has no Modal credentials.

    Returns:
        The record with ``inputs``. With no Volume, the record as it is: CI then fails it,
        because no runner can rerun it.
    """
    if volume is None:
        print(f"{kept['strategy']}: no Modal credentials, so the inputs are not saved and CI"
              " can't rerun this record (#2003)", file=sys.stderr)  # fmt: skip
        return dict(kept)
    blob = dump(data, venue, regime)
    found = digest(blob)
    with volume.batch_upload(force=True) as batch:
        batch.put_file(io.BytesIO(blob), str(path(kept["strategy"], found)))
    return {**kept, INPUTS: found}
