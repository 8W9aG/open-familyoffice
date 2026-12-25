"""A portfolio's weighting rules, and the readers of its weighting, window, cap and buffer fields.

A portfolio weighs its strategies by fixed weights, equal weights, a windowed rule
(#612, #614), the shared pool (#1427), or a regime (#3126). In the shared pool, each strategy
takes the capital that its targets use now. A regime switches between two sets of weights
(:mod:`switching.regime`).
"""

from __future__ import annotations

import math
from datetime import date, datetime
from pathlib import Path
from typing import Any

from open_familyoffice.fields import RegistryError, choice
from open_familyoffice.switching.regime import REGIME

# How a portfolio weighs its strategies when no holding has a fixed weight (#612, #614).
WINDOWED_WEIGHTINGS = ("inverse_volatility", "hrp", "shrunk_min_variance")
# Each strategy takes the capital its targets use now, from one pool (#1427).
SHARED_POOL = "shared_pool"
# The weights switch with a condition on the market (#3126).
WEIGHTINGS = ("equal", *WINDOWED_WEIGHTINGS, SHARED_POOL, REGIME)


def fixed_weights(path: Path, weights: list[float | None]) -> list[float]:
    """The holdings' fixed weights, after a check that all or none have one.

    Args:
        path: The portfolio's file.
        weights: Each holding's weight, or None.

    Returns:
        The weights, or none.

    Raises:
        RegistryError: Only some holdings have a weight, or the weights don't sum to 1.
    """
    given = [w for w in weights if w is not None]
    if given and len(given) < len(weights):
        raise RegistryError(f"{path}: give every strategy a weight, or none")
    if given and not math.isclose(sum(given), 1.0):
        raise RegistryError(f"{path}: the weights sum to {sum(given):g}, not 1")
    return given


def read_weighting(
    path: Path, f: dict[str, Any], given: list[float]
) -> tuple[str | None, int | None]:
    """A portfolio's weighting rule and its window, and a check that they fit its weights.

    Args:
        path: The portfolio's file.
        f: Its fields.
        given: The holdings' fixed weights.

    Returns:
        The weighting, or None, and the window, or None.

    Raises:
        RegistryError: A rule is given with fixed weights, a window without a windowed
            weighting, or a windowed weighting without a window of 2 or more bars.
    """
    weighting = choice(path, "weighting", f["weighting"], WEIGHTINGS) if "weighting" in f else None
    window = f.get("window")
    if weighting is not None and given:
        raise RegistryError(f"{path}: give fixed weights or a weighting, not both")
    if (weighting in WINDOWED_WEIGHTINGS) != (window is not None):
        raise RegistryError(
            f"{path}: a window goes with a windowed weighting "
            f"({', '.join(WINDOWED_WEIGHTINGS)}), and only with it"
        )
    if window is not None and (isinstance(window, bool) or not isinstance(window, int)
                               or window < 2):  # fmt: skip
        raise RegistryError(f"{path}: the window is {window!r}: give 2 bars or more")
    return weighting, window


def read_cap(path: Path, f: dict[str, Any], weighting: str | None) -> float | None:
    """A shared-pool portfolio's cap: the most capital that one strategy takes (#1427).

    Args:
        path: The portfolio's file.
        f: Its fields.
        weighting: Its weighting.

    Returns:
        The cap, or None when the portfolio gives none.

    Raises:
        RegistryError: A cap is given without the shared_pool weighting, or it is not a
            number above 0 and at most 1.
    """
    if "cap" not in f:
        return None
    cap = f["cap"]
    if weighting != SHARED_POOL:
        raise RegistryError(
            f"{path}: a cap goes with the {SHARED_POOL} weighting, and only with it"
        )
    if isinstance(cap, bool) or not isinstance(cap, int | float) or not 0 < cap <= 1:
        raise RegistryError(f"{path}: the cap is {cap!r}: give a share above 0 and at most 1")
    return float(cap)


def read_buffer(path: Path, f: dict[str, Any]) -> float | None:
    """A portfolio's trading buffer on its net weights (#1640).

    The buffer has the meaning of a strategy's ``rule.sizing.buffer`` (#1429). A held net
    weight stays when its target differs from it by at most ``buffer`` times its size.

    Args:
        path: The portfolio's file.
        f: Its fields.

    Returns:
        The buffer, or None when the portfolio gives none.

    Raises:
        RegistryError: The buffer is not a number above 0 and at most 1.
    """
    if "buffer" not in f:
        return None
    buffer = f["buffer"]
    if isinstance(buffer, bool) or not isinstance(buffer, int | float) or not 0 < buffer <= 1:
        raise RegistryError(f"{path}: the buffer is {buffer!r}: give a share above 0 and at most 1")
    return float(buffer)


def read_chosen_by_results(path: Path, f: dict[str, Any]) -> date | None:
    """When a portfolio's members were chosen by their own results (#4253).

    Args:
        path: The portfolio's file.
        f: Its fields.

    Returns:
        The choice date, or None when the portfolio gives none.

    Raises:
        RegistryError: The value is not an ISO 8601 date.
    """
    if "chosen_by_results" not in f:
        return None
    value = f["chosen_by_results"]
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise RegistryError(f"{path}: chosen_by_results {value!r} is not an ISO 8601 date")
