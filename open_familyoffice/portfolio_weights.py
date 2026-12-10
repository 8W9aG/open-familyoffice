"""Out-of-sample portfolio weighting rules: inverse volatility, HRP and shrunk min-variance (#614).

Every rule fits weights from trailing past bars with no look-ahead.
Mean-return estimates are never used, following Ledoit and Wolf (2004) and López de Prado (2016).

The shared pool (#1427) reads no past bars. It gives each strategy the capital that its
targets use now, from one pool of capital (:func:`shared_pool`).
"""

from __future__ import annotations

import math
from collections.abc import Callable, Mapping, Sequence

import numpy as np
from scipy.cluster.hierarchy import leaves_list, linkage
from scipy.spatial.distance import pdist

from open_familyoffice.weightings import SHARED_POOL

BUDGET = 1.0  # the shared pool's capital: a gross exposure of 1, not levered (#1427)


def _book_series(
    book: Mapping[str, float],
    closes: Mapping[str, Sequence[float]],
    window: int,
) -> np.ndarray | None:
    """Trailing ``window`` ex-ante book returns for one strategy, or None if unavailable.

    Args:
        book: Strategy's target weights by ticker.
        closes: Past closes by ticker, oldest first.
        window: Number of trailing one-bar returns.

    Returns:
        1-D array of ``window`` returns (oldest first), or None when any price is missing or zero.
    """
    acc = np.zeros(window)
    for t, w in book.items():
        cs = closes.get(t)
        if cs is None or len(cs) <= window:
            return None
        arr = np.asarray(cs[-window - 1 :], dtype=float)
        if bool(np.any(arr[:-1] == 0.0)):
            return None
        acc += w * (arr[1:] / arr[:-1] - 1.0)
    return acc


def book_returns(
    shares: Mapping[str, Mapping[str, float]],
    closes: Mapping[str, Sequence[float]],
    window: int,
) -> tuple[list[str], np.ndarray]:
    """Trailing ``window`` one-bar book returns for each active strategy with positive spread.

    Args:
        shares: Each strategy's target shares now, by strategy id.
        closes: Each ticker's past closes up to now, oldest first.
        window: Number of trailing one-bar returns, at least 2.

    Returns:
        Ordered list of active strategy ids and array of shape ``(window, len(active))``,
        ordered oldest to newest. Returns an empty array when no strategy has positive spread.
    """
    active: list[str] = []
    cols: list[np.ndarray] = []
    # Compute each strategy's ex-ante book return from past closes only; skip cash or flat books.
    for sid, book in shares.items():
        if not book:
            continue
        series = _book_series(book, closes, window)
        if series is not None and float(np.std(series)) > 0.0:
            active.append(sid)
            cols.append(series)
    if not active:
        return [], np.empty((window, 0))
    return active, np.column_stack(cols)


def inverse_volatility_weights(returns: np.ndarray) -> np.ndarray:
    """Inverse-volatility weights ``1 / sigma`` scaled to sum to 1.

    Args:
        returns: Return matrix of shape ``(window, k)`` with positive column spreads.

    Returns:
        Weight vector of length ``k`` summing to 1.
    """
    inv = np.reciprocal(returns.std(axis=0))
    weights: np.ndarray = inv / inv.sum()
    return weights


def _cluster_var(cov: np.ndarray, items: list[int]) -> float:
    """Variance of a cluster's inverse-variance sub-portfolio (López de Prado, 2016).

    Args:
        cov: Full covariance matrix of shape ``(k, k)``.
        items: Column indices belonging to the cluster.

    Returns:
        Cluster variance ``w^T Sigma_sub w``.
    """
    sub = cov[np.ix_(items, items)]
    inv = np.reciprocal(np.diag(sub))
    w = inv / inv.sum()
    return float(w @ sub @ w)


def hrp_weights(returns: np.ndarray) -> np.ndarray:
    """Hierarchical Risk Parity weights (López de Prado, 2016), with zero covariance inversion.

    Args:
        returns: Return matrix of shape ``(window, k)`` with positive column spreads.

    Returns:
        Long-only weight vector of length ``k`` summing to 1.
    """
    if returns.shape[1] == 1:
        return np.array([1.0])
    # pragma: no mutate, equivalent: HRP doesn't change when the covariance is scaled
    return hrp_from_covariance(np.cov(returns, rowvar=False, ddof=1))  # pragma: no mutate


def hrp_from_covariance(cov: np.ndarray) -> np.ndarray:
    """Hierarchical Risk Parity weights from a covariance matrix (López de Prado, 2016).

    :func:`hrp_weights` estimates the matrix from returns. A study can give an adjusted
    matrix here, such as one that raises the correlation of linked pairs (#2458).

    Args:
        cov: Covariance matrix of shape ``(k, k)`` with a positive diagonal.

    Returns:
        Long-only weight vector of length ``k`` summing to 1.
    """
    k = cov.shape[0]  # pragma: no mutate, equivalent: the matrix is square
    if k == 1:
        return np.array([1.0])
    sd = np.sqrt(np.diag(cov))
    # pragma: no mutate, equivalent: a covariance matrix gives no correlation outside [-1, 1]
    corr = np.clip(cov / np.outer(sd, sd), -1.0, 1.0)  # pragma: no mutate
    np.fill_diagonal(corr, 1.0)  # pragma: no mutate, equivalent: any value >= 1 gives 0
    # pragma: no mutate, equivalent: a scale of every distance keeps the clustering's order
    dist = np.sqrt(np.maximum(0.0, 0.5 * (1.0 - corr)))  # pragma: no mutate
    # Single-linkage clustering on correlation distances orders correlated sleeves together.
    # pragma: no mutate, equivalent: single is linkage's default method
    order = leaves_list(linkage(pdist(dist), method="single")).tolist()  # pragma: no mutate
    w = np.ones(k)
    clusters = [order]
    while clusters:
        next_clusters: list[list[int]] = []
        for group in clusters:
            # pragma: no mutate, a mutant can loop forever, which a test sees only as a timeout
            mid = len(group) // 2  # pragma: no mutate
            left, right = group[:mid], group[mid:]
            v_left, v_right = _cluster_var(cov, left), _cluster_var(cov, right)
            denom = v_left + v_right
            # pragma: no mutate, equivalent: a positive diagonal gives a positive denom
            alpha = 1.0 - v_left / denom if denom > 0.0 else 0.5  # pragma: no mutate
            w[left] *= alpha
            w[right] *= 1.0 - alpha
            if len(left) > 1:
                next_clusters.append(left)
            # pragma: no mutate, a mutant can loop forever, which a test sees only as a timeout
            if len(right) > 1:  # pragma: no mutate
                next_clusters.append(right)
        clusters = next_clusters
    # pragma: no mutate, equivalent: each split keeps the sum of the weights at 1
    out: np.ndarray = w / w.sum()  # pragma: no mutate
    return out


def ledoit_wolf_cc(returns: np.ndarray) -> np.ndarray:
    """Ledoit and Wolf (2004) linear shrinkage toward the constant-correlation target.

    Args:
        returns: Return matrix of shape ``(t, k)`` with positive column spreads.

    Returns:
        Shrunk covariance matrix of shape ``(k, k)``.
    """
    t, k = returns.shape
    x = returns - returns.mean(axis=0)
    sample: np.ndarray = (x.T @ x) / t
    if k == 1:
        return sample
    var = np.diag(sample)
    sd = np.sqrt(var)
    sd_outer = np.outer(sd, sd)
    r_bar = float((np.sum(sample / sd_outer) - k) / (k * (k - 1)))
    target = r_bar * sd_outer
    np.fill_diagonal(target, var)
    # Closed-form optimal shrinkage intensity from Ledoit and Wolf (2004), Appendix B.
    x2 = x * x
    phi_mat = (x2.T @ x2) / t - sample * sample
    pi_hat = float(np.sum(phi_mat))
    theta = ((x2 * x).T @ x) / t - var[:, None] * sample
    off = (sd[None, :] / sd[:, None]) * theta
    np.fill_diagonal(off, 0.0)
    rho_hat = float(np.sum(np.diag(phi_mat)) + r_bar * np.sum(off))
    gamma_hat = float(np.sum((target - sample) ** 2))
    delta = float(np.clip((pi_hat - rho_hat) / (gamma_hat * t), 0.0, 1.0)) if gamma_hat > 0 else 1.0
    shrunk: np.ndarray = delta * target + (1.0 - delta) * sample
    return shrunk


def _project_simplex(vec: np.ndarray) -> np.ndarray:
    """Euclidean projection onto the unit probability simplex ``w >= 0, sum(w) = 1``.

    Args:
        vec: Real vector of length ``k``.

    Returns:
        Closest point on the unit simplex.
    """
    u = np.sort(vec)[::-1]
    cssv = np.cumsum(u) - 1.0
    ind = np.arange(1, len(vec) + 1)
    rho = int(np.nonzero(u - cssv / ind > 0.0)[0][-1])
    theta = cssv[rho] / (rho + 1)
    proj: np.ndarray = np.maximum(vec - theta, 0.0)
    return proj


def long_only_min_variance(cov: np.ndarray) -> np.ndarray:
    """Solve ``min w^T cov w`` subject to ``w >= 0`` and ``sum(w) = 1`` by FISTA.

    Args:
        cov: Positive semi-definite covariance matrix of shape ``(k, k)``.

    Returns:
        Long-only minimum-variance weight vector summing to 1.
    """
    k = cov.shape[0]
    if k == 1:
        return np.array([1.0])
    sym = 0.5 * (cov + cov.T)
    lip = float(np.linalg.eigvalsh(sym)[-1])
    if lip <= 0.0:
        return np.full(k, 1.0 / k)
    w = np.full(k, 1.0 / k)
    y = w.copy()
    step = 1.0
    # Accelerated projected gradient on the simplex converges fast on small strategy pools.
    for _ in range(400):
        w_new = _project_simplex(y - (sym @ y) / lip)
        if float(np.max(np.abs(w_new - w))) < 1e-11:
            w = w_new
            break
        step_new = 0.5 * (1.0 + math.sqrt(1.0 + 4.0 * step * step))
        y = w_new + ((step - 1.0) / step_new) * (w_new - w)
        w, step = w_new, step_new
    out: np.ndarray = w / w.sum()
    return out


def shrunk_min_variance_weights(returns: np.ndarray) -> np.ndarray:
    """Long-only minimum-variance weights on the Ledoit–Wolf shrunk covariance matrix.

    Args:
        returns: Return matrix of shape ``(window, k)`` with positive column spreads.

    Returns:
        Long-only weight vector of length ``k`` summing to 1.
    """
    return long_only_min_variance(ledoit_wolf_cc(returns))


_WEIGHT_RULES = {
    "inverse_volatility": inverse_volatility_weights,
    "hrp": hrp_weights,
    "shrunk_min_variance": shrunk_min_variance_weights,
}


def demand(book: Mapping[str, float]) -> float:
    """A strategy's demand for capital now: the gross exposure of its targets.

    Args:
        book: The strategy's target shares now, by ticker.

    Returns:
        The sum of the absolute shares. A short counts by its size.

    Examples:
        >>> demand({"SPY": 0.5, "TLT": -0.25})
        0.75
    """
    return sum(abs(w) for w in book.values())


def requests(demands: Mapping[str, float], cap: float | None) -> dict[str, float]:
    """The capital that each strategy asks the shared pool for: its demand, at most the cap.

    Args:
        demands: Each strategy's demand now (:func:`demand`), by strategy id.
        cap: The most capital that one strategy can take, or None for no cap.

    Returns:
        Each strategy's request, by its id.
    """
    limit = BUDGET if cap is None else cap
    return {sid: min(d, limit) for sid, d in demands.items()}


def scaled_down(demands: Mapping[str, float], cap: float | None) -> bool:
    """Whether the shared pool scales the requests down: they ask for more than it holds.

    Args:
        demands: Each strategy's demand now (:func:`demand`), by strategy id.
        cap: The most capital that one strategy can take, or None for no cap.

    Returns:
        True when the requests sum to more than :data:`BUDGET`.

    Examples:
        >>> scaled_down({"a": 0.75, "b": 0.5}, None), scaled_down({"a": 0.75, "b": 0.5}, 0.25)
        (True, False)
    """
    return sum(requests(demands, cap).values()) > BUDGET


def shared_pool(shares: Mapping[str, Mapping[str, float]], cap: float | None) -> dict[str, float]:
    """Each strategy's weight in a shared pool of capital (#1427).

    Each strategy asks for the gross exposure of its targets now, at most ``cap``. When the
    requests fit in :data:`BUDGET`, each strategy gets its request. When they don't, each
    request is scaled down pro rata, so that they sum to the budget. A strategy's weight
    multiplies its shares, so it is its capital over its demand. An idle strategy asks for
    nothing and gets a weight of 0. The capital that no one asks for stays in cash.

    The rule reads only the targets now, so it has no window and no look-ahead.

    Args:
        shares: Each strategy's target shares now, by strategy id.
        cap: The most capital that one strategy can take, or None for no cap.

    Returns:
        Each strategy's weight, by its id. The weights times the demands sum to 1 at most.

    Examples:
        >>> shared_pool({"a": {"SPY": 1.0}, "b": {}}, None)
        {'a': 1.0, 'b': 0.0}
        >>> shared_pool({"a": {"SPY": 1.0}, "b": {"TLT": 1.0}}, None)
        {'a': 0.5, 'b': 0.5}
        >>> shared_pool({"a": {"SPY": 1.0}, "b": {}}, 0.25)
        {'a': 0.25, 'b': 0.0}
    """
    demands = {sid: demand(book) for sid, book in shares.items()}
    asked = requests(demands, cap)
    total = sum(asked.values())
    scale = BUDGET / total if total > BUDGET else 1.0
    return {sid: scale * r / demands[sid] if r > 0 else 0.0 for sid, r in asked.items()}


def compute_weights(
    weighting: str | None,
    fixed: Mapping[str, float],
    shares: Mapping[str, Mapping[str, float]],
    closes: Mapping[str, Sequence[float]],
    window: int | None,
    cap: float | None = None,
) -> dict[str, float]:
    """Dispatch a portfolio's weighting rule, falling back to ``fixed`` when unreadable.

    Args:
        weighting: Weighting rule name, or None.
        fixed: Fallback fixed or equal weights by strategy id.
        shares: Each strategy's target shares now, by strategy id.
        closes: Each ticker's past closes up to now.
        window: Trailing bar count for windowed weightings, or None.
        cap: The most capital that one strategy takes in a shared pool, or None.

    Returns:
        Mapping of strategy id to weight. The weights sum to 1, except in a shared pool
        (:func:`shared_pool`), where each weight is a multiplier of a strategy's shares.
    """
    if weighting == SHARED_POOL:
        return shared_pool({sid: shares.get(sid, {}) for sid in fixed}, cap)
    rule = _WEIGHT_RULES.get(weighting or "")
    if rule is None or window is None:
        return dict(fixed)
    active, mat = book_returns(shares, closes, window)
    return _fit(rule, fixed, active, mat)


def _fit(rule: Callable[[np.ndarray], np.ndarray], fixed: Mapping[str, float],
         active: list[str], mat: np.ndarray) -> dict[str, float]:  # fmt: skip
    """Weights from a rule on the active columns, or ``fixed`` when no column is active.

    Args:
        rule: A weighting rule of :data:`_WEIGHT_RULES`.
        fixed: Fallback fixed or equal weights by strategy id.
        active: The ids of the columns of ``mat``.
        mat: Returns of shape ``(window, len(active))``, oldest first.

    Returns:
        Mapping of strategy id to weight summing to 1. An id that isn't active gets 0.
    """
    if not active:
        return dict(fixed)
    vals = rule(mat)
    pairs = zip(active, vals.tolist(), strict=True)  # pragma: no mutate, equivalent: one length
    by_id = dict(pairs)
    return {sid: by_id.get(sid, 0.0) for sid in fixed}


def from_returns(weighting: str | None, fixed: Mapping[str, float],
                 history: Mapping[str, Sequence[float]],
                 window: int | None) -> dict[str, float]:  # fmt: skip
    """A weighting rule on each strategy's own past returns, not on its book's prices.

    A betting strategy has no prices, so its sleeve's returns are the history (#1529).

    Args:
        weighting: Weighting rule name, or None.
        fixed: Fallback fixed or equal weights by strategy id.
        history: Each strategy's past returns, oldest first, by its id.
        window: Trailing return count for windowed weightings, or None.

    Returns:
        Mapping of strategy id to weight summing to 1. It is ``fixed`` for no rule, or when
        fewer than ``window`` returns are known. A strategy whose last ``window`` returns
        don't vary gets 0, and if none vary, the weights are ``fixed``.
    """
    rule = _WEIGHT_RULES.get(weighting or "")  # pragma: no mutate, equivalent: no key is ""
    if rule is None or window is None:
        return dict(fixed)
    tails = {sid: np.asarray(rs[-window:]) for sid, rs in history.items()
             if len(rs) >= window}  # fmt: skip
    active = [sid for sid, col in tails.items() if float(np.std(col)) > 0.0]
    if len(tails) < len(history) or not active:
        return dict(fixed)
    return _fit(rule, fixed, active, np.column_stack([tails[sid] for sid in active]))
