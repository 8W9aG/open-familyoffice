"""The dependency graph's edges, its first method and its versions in the store (#187)."""

from datetime import UTC, datetime, timedelta, timezone

import numpy as np
import pytest

from open_familyoffice.evaluation.stats.haircut import bh
from open_familyoffice.graph import graph as g
from open_familyoffice.store.store import Store

N = 600
TIMES = [(datetime(2000, 1, 1, tzinfo=UTC) + timedelta(days=i)).isoformat() for i in range(N)]


def led(seed=0, beta=0.5, lag=2, flip=False):
    """x, y that follows x at the lag with the coefficient beta, and an unrelated z."""
    rng = np.random.default_rng(seed)
    x, z = rng.standard_normal(N), rng.standard_normal(N)
    coef = np.full(N, beta)
    if flip:
        coef[N // 3 : 2 * N // 3] = -beta  # the middle third has the other sign
    y = np.r_[np.zeros(lag), coef[lag:] * x[:-lag]] + rng.standard_normal(N)
    return {"x": list(x), "y": list(y), "z": list(z)}


def edge(**kw):
    base = {"source": "x", "target": "y", "method": "granger", "lag": 1, "sign": 1,
            "size": 0.5, "error": 0.1, "p": 0.001, "q": 0.01, "frequency": "daily",
            "start": TIMES[0], "end": TIMES[-1], "stable": True, "held": True}  # fmt: skip
    return g.Edge(**(base | kw))


def test_a_planted_effect_is_found_with_its_sign_lag_and_size():
    edges = g.granger_edges(led(), TIMES, "daily", lags=3)
    assert len(edges) == 3 * 2 * 3  # every ordered pair at every lag: the whole search
    usable = [(e.source, e.target, e.lag) for e in edges if e.usable]
    assert ("x", "y", 2) in usable and ("x", "y", 3) in usable
    assert not any(t == "x" or s == "z" or t == "z" for s, t, _ in usable)
    best = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 2))
    assert best.sign == 1 and best.size == pytest.approx(0.5, abs=0.15)
    assert 0 < best.error < 0.1 and best.p < 1e-10
    assert (best.kind, best.method, best.frequency) == ("predictive", "granger", "daily")
    assert (best.start, best.end) == (TIMES[0], TIMES[479])  # the held-out fifth is not in it
    one = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 1))
    assert one.p > 0.001  # at lag 1 the model has no lag 2


def test_the_q_values_are_bh_across_the_whole_search():
    edges = g.granger_edges(led(), TIMES, "daily", lags=2)
    assert [e.q for e in edges] == pytest.approx(bh([e.p for e in edges]))


def test_independent_series_give_few_discoveries():
    found = 0
    for seed in range(10):
        data = {k: list(np.random.default_rng([seed, i]).standard_normal(N))
                for i, k in enumerate("abc")}  # fmt: skip
        found += sum(e.usable for e in g.granger_edges(data, TIMES, "daily", lags=2))
    assert found <= 3  # 120 tests at a 10% FDR, each also needing a stable, held sign


def test_a_sign_that_flips_between_periods_is_not_stable():
    edges = g.granger_edges(led(beta=0.8, flip=True), TIMES, "daily", lags=2)
    flipped = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 2))
    assert not flipped.stable and not flipped.usable
    steady = next(e for e in g.granger_edges(led(beta=0.8), TIMES, "daily", lags=2)
                  if (e.source, e.target, e.lag) == ("x", "y", 2))  # fmt: skip
    assert steady.stable and steady.held


def test_a_sign_that_turns_after_the_holdout_starts_is_not_held():
    data = led(beta=0.8)
    x, y = np.asarray(data["x"]), np.asarray(data["y"])
    y[480:] = np.r_[-0.8 * x[478:-2]] + np.random.default_rng(9).standard_normal(N - 480)
    e = next(e for e in g.granger_edges({"x": list(x), "y": list(y)}, TIMES, "daily", lags=2)
             if (e.source, e.target, e.lag) == ("x", "y", 2))  # fmt: skip
    assert e.stable and not e.held and not e.usable


@pytest.mark.parametrize(("series", "times", "message"), [
    ({"x": [0.0] * N}, TIMES, "^a graph needs at least two series$"),
    ({"x": [0.0] * N, "y": [0.0] * 5}, TIMES, "^y has 5 values and there are 600 times$"),
    ({"x": [0.0] * 40, "y": [0.0] * 40}, TIMES[:40], "^each period has 8 times, too few for 5"),
])  # fmt: skip
def test_bad_input_is_refused(series, times, message):
    with pytest.raises(ValueError, match=message):
        g.granger_edges(series, times, "daily")


def test_each_period_needs_more_rows_than_coefficients():
    """With one lag, a period of 4 times has 3 rows for 3 coefficients: too few. 5 is enough."""
    short = {k: list(np.random.default_rng(i).standard_normal(20)) for i, k in enumerate("xy")}
    with pytest.raises(ValueError, match="^each period has 4 times, too few for 1 lags$"):
        g.granger_edges(short, TIMES[:20], "daily", lags=1)  # its held-out end is 4 times
    longer = {k: list(np.random.default_rng(i).standard_normal(25)) for i, k in enumerate("xy")}
    assert len(g.granger_edges(longer, TIMES[:25], "daily", lags=1)) == 2  # 5 held out


def test_the_periods_are_separate_and_the_holdout_is_the_end(monkeypatch):
    lengths = []
    real = g._sign

    def spy(cause, effect, lag):
        lengths.append((len(cause), len(effect)))
        return real(cause, effect, lag)

    monkeypatch.setattr(g, "_sign", spy)
    g.granger_edges({k: led()[k] for k in "xy"}, TIMES, "daily", lags=1)
    assert lengths == [(160, 160)] * 3 + [(120, 120)] + [(160, 160)] * 3 + [(120, 120)]


def test_a_negative_effect_has_a_negative_sign():
    e = next(e for e in g.granger_edges(led(beta=-0.5), TIMES, "daily", lags=2)
             if (e.source, e.target, e.lag) == ("x", "y", 2))  # fmt: skip
    assert e.sign == -1 and e.size == pytest.approx(-0.5, abs=0.15)
    assert e.stable and e.held and e.usable


def test_p_is_the_wald_test_of_the_sources_lags_with_hac_errors():
    """The same regression by hand: the χ² test of the source's coefficients only."""
    from scipy.stats import chi2
    from statsmodels.regression.linear_model import OLS

    data = led(beta=0.1)
    x, y = np.asarray(data["x"][:480]), np.asarray(data["y"][:480])  # the fit leaves out 120
    for lag in (1, 2):
        rows = range(lag, 480)
        own = [[y[t - k] for t in rows] for k in range(1, lag + 1)]
        other = [[x[t - k] for t in rows] for k in range(1, lag + 1)]
        design = np.column_stack([np.ones(480 - lag), *own, *other])
        fit = OLS(y[lag:], design).fit(cov_type="HAC", cov_kwds={"maxlags": lag})
        b, v = fit.params[1 + lag :], fit.cov_params()[1 + lag :, 1 + lag :]
        expected = chi2.sf(float(b @ np.linalg.solve(v, b)), lag)
        e = next(e for e in g.granger_edges(data, TIMES, "daily", lags=2)
                 if (e.source, e.target, e.lag) == ("x", "y", lag))  # fmt: skip
        assert e.p == pytest.approx(expected, rel=1e-9)
        assert e.size == pytest.approx(float(b.sum()), rel=1e-12)


def test_the_defaults_are_the_proposals():
    assert (g.FDR, g.LAGS, g.HOLDOUT, g.PERIODS) == (0.10, 5, 0.2, 3)
    assert set(g.METHODS.values()) == {"predictive", "causal"}
    assert {k for k, v in g.METHODS.items() if v == "causal"} == {"event study", "instrument"}


def test_an_edge_is_usable_only_when_it_passes_all_three():
    assert edge().usable
    assert edge(q=0.10).usable and not edge(q=0.11).usable
    assert not edge(stable=False).usable and not edge(held=False).usable
    assert edge(method="event study").kind == "causal"


def test_an_edge_round_trips_and_refuses_an_unknown_method():
    e = edge()
    assert g.Edge.from_dict(e.to_dict() | {"as_of": "ignored"}) == e
    with pytest.raises(ValueError, match="^method 'vibes' is not one of granger, pcmci"):
        g.Edge.from_dict(e.to_dict() | {"method": "vibes"})


def test_the_store_keeps_each_version_and_reads_the_one_as_of_a_time(tmp_path):
    store = Store(tmp_path)
    first, second = datetime(2026, 1, 1, tzinfo=UTC), datetime(2026, 2, 1, tzinfo=UTC)
    store.save_graph("macro", first, [edge(), edge(target="z")])
    store.save_graph("macro", second, [edge(size=0.7)])
    assert store.graph("macro", first - timedelta(seconds=1)) == (None, [])
    assert store.graph("macro", first + timedelta(days=3)) == (first, [edge(), edge(target="z")])
    assert store.graph("macro", second) == (second, [edge(size=0.7)])
    assert store.graph("other", second) == (None, [])
    assert (tmp_path / "graphs" / "macro.jsonl").is_file()
    store.save_graph("us/macro", first, [edge()])  # a slash stays in the file's name
    assert (tmp_path / "graphs" / "us%2Fmacro.jsonl").is_file()


def test_versions_compare_as_times_not_as_text(tmp_path):
    store = Store(tmp_path)
    plus = datetime(2026, 1, 1, 22, tzinfo=timezone(timedelta(hours=10)))  # 12:00 UTC
    store.save_graph("macro", datetime(2026, 1, 1, 3, tzinfo=UTC), [edge()])
    store.save_graph("macro", plus, [edge(size=0.9)])
    assert store.graph("macro", datetime(2026, 1, 2, tzinfo=UTC))[1] == [edge(size=0.9)]


def test_a_version_must_be_later_and_have_a_time_zone(tmp_path):
    store = Store(tmp_path)
    at = datetime(2026, 1, 1, tzinfo=UTC)
    store.save_graph("macro", at, [edge()])
    with pytest.raises(ValueError,
                       match=r"^macro has a granger version as of 2026-01-01T00:00:00\+00:00 "
                             r"already$"):  # fmt: skip
        store.save_graph("macro", at - timedelta(days=1), [edge(method="pcmci"), edge()])
    with pytest.raises(ValueError, match="^as_of needs a time zone$"):
        store.save_graph("macro", datetime(2027, 1, 1), [edge()])


def test_each_method_keeps_its_own_builds_and_the_graph_is_each_ones_latest(tmp_path):
    store = Store(tmp_path)
    jan, feb, mar = (datetime(2026, m, 1, tzinfo=UTC) for m in (1, 2, 3))
    store.save_graph("g", jan, [edge(method="pcmci", size=0.1), edge(size=0.2)])
    store.save_graph("g", feb, [edge(size=0.3)])  # Granger ends, and PCMCI fails
    store.save_graph("g", feb, [])  # no edge: nothing to keep, and no refusal
    store.save_graph("g", mar, [edge(size=0.4)])
    store.save_graph("g", mar, [edge(method="pcmci", size=0.5), edge(method="pcmci", size=0.6)])
    assert store.builds("g", feb) == {"pcmci": (jan, [edge(method="pcmci", size=0.1)]),
                                      "granger": (feb, [edge(size=0.3)])}  # fmt: skip
    assert store.graph("g", feb) == (feb, [edge(method="pcmci", size=0.1), edge(size=0.3)])
    assert store.builds("g", mar) == {
        "pcmci": (mar, [edge(method="pcmci", size=0.5), edge(method="pcmci", size=0.6)]),
        "granger": (mar, [edge(size=0.4)])}  # fmt: skip
    assert store.builds("g", jan - timedelta(seconds=1)) == {}
    with pytest.raises(ValueError, match="^g has a pcmci version as of 2026-03-01"):
        store.save_graph("g", mar, [edge(method="pcmci")])


def test_bh_matches_a_worked_example():
    assert bh([0.01, 0.04, 0.03, 0.2]) == pytest.approx([0.04, 0.16 / 3, 0.16 / 3, 0.2])
    assert bh([0.9, 0.8]) == [0.9, 0.9]  # q is at most 1, and keeps the order
    assert bh([0.6, 0.6, 0.6]) == pytest.approx([0.6, 0.6, 0.6])


def test_normal_scores_maps_ranks_keeps_missing_and_winsorizes_tails():
    import math

    from scipy.stats import norm

    raw = np.array([[10.0, g.MISSING], [30.0, 5.0], [20.0, g.MISSING], [40.0, g.MISSING]])
    plain = g.normal_scores(raw)
    assert plain[:, 0] == pytest.approx(norm.ppf([0.2, 0.6, 0.4, 0.8]))
    assert plain[1, 1] == 5.0  # fewer than 2 observed values: left untouched
    assert plain[0, 1] == g.MISSING and plain[2, 1] == g.MISSING

    # Winsorized scores clamp extreme ranks at delta = 1 / (4 * n^0.25 * sqrt(pi * log(n))).
    n = 2000
    col = np.arange(float(n)).reshape(-1, 1)
    delta = 1.0 / (4.0 * n**0.25 * math.sqrt(math.pi * math.log(n)))
    win = g.normal_scores(col, winsorize=True)
    assert win[0, 0] == pytest.approx(norm.ppf(delta))
    assert win[-1, 0] == pytest.approx(norm.ppf(1.0 - delta))
    assert win[0, 0] == win[1, 0]  # both extreme ranks clamp to the same threshold
    assert win[n // 2, 0] == pytest.approx(norm.ppf((n // 2 + 1) / (n + 1)))


def test_pcmci_edges_supports_normal_and_winsorized_scores_and_refuses_unknown():
    data = led(beta=0.8, lag=1)
    plain = g.pcmci_edges(data, TIMES, "daily", lags=2, jobs=1, scores="normal")
    win = g.pcmci_edges(data, TIMES, "daily", lags=2, jobs=1, scores="winsorized")
    for edges in (plain, win):
        hit = next(e for e in edges if (e.source, e.target, e.lag) == ("x", "y", 1))
        assert hit.usable and hit.sign == 1 and hit.p < 1e-6
    assert (
        next(e for e in plain if (e.source, e.target, e.lag) == ("x", "y", 1)).size
        != next(e for e in win if (e.source, e.target, e.lag) == ("x", "y", 1)).size
    )
    with pytest.raises(ValueError, match="^scores 'bogus' is not one of none, normal, winsorized$"):
        g.pcmci_edges(data, TIMES, "daily", lags=1, jobs=1, scores="bogus")
    with pytest.raises(ValueError, match="^scores 'bogus' is not one of none, normal, winsorized$"):
        g._mci(np.zeros((10, 2)), ["x", "y"], 1, scores="bogus")
    fixed = {0: [], 1: []}
    _, kept = g.pcmci_parallel.run_mci(
        np.column_stack([data["x"], data["y"]]),
        ["x", "y"],
        1,
        parents=fixed,
        alpha=0.05,
        missing=g.MISSING,
        level=0.9,
        jobs=2,
    )
    assert kept == fixed


def test_run_mci_in_one_process_transforms_searches_every_lag_and_keeps_val_only():
    rng = np.random.default_rng(1)
    x = rng.standard_normal(500)
    y = np.zeros(500)
    y[2:] = 0.8 * x[:-2]
    y += 0.5 * rng.standard_normal(500)
    data = np.column_stack([x, y])
    kw = {"alpha": g.PC_ALPHA, "missing": g.MISSING, "level": g.LEVEL, "jobs": 1}
    for scores, winsorize in (("normal", False), ("winsorized", True)):
        via, _ = g.pcmci_parallel.run_mci(data, ["x", "y"], 2, scores=scores, **kw)
        given = g.normal_scores(data, winsorize=winsorize)
        direct, _ = g.pcmci_parallel.run_mci(given, ["x", "y"], 2, scores="none", **kw)
        np.testing.assert_array_equal(via["val_matrix"], direct["val_matrix"])
    # PC1 searches lags up to 2, so it finds x two steps before y.
    _, parents = g.pcmci_parallel.run_mci(data, ["x", "y"], 2, **kw)
    assert (0, -2) in parents[1]
    full, _ = g.pcmci_parallel.run_mci(data, ["x", "y"], 2, **kw)
    vals, _ = g.pcmci_parallel.run_mci(data, ["x", "y"], 2, val_only=True, **kw)
    assert "p_matrix" in full and "p_matrix" not in vals


def test_usable_builds_drop_the_previous_edges_even_when_none_replace_them(tmp_path):
    store = Store(tmp_path)
    jan, feb = (datetime(2026, m, 1, tzinfo=UTC) for m in (1, 2))
    store.save_graph("g", jan, [edge(), edge(method="pcmci"), edge(method="pcmci", q=1)])
    store.save_graph("g", feb, [edge(q=1)])
    assert store.builds("g", feb, usable_only=True) == {
        "granger": (feb, []),
        "pcmci": (jan, [edge(method="pcmci")]),
    }


def test_graph_builds_report_the_file_and_line_of_a_broken_record(tmp_path):
    store = Store(tmp_path)
    at = datetime(2026, 1, 1, tzinfo=UTC)
    store.save_graph("g", at, [edge()])
    with (tmp_path / "graphs" / "g.jsonl").open("a") as stream:
        stream.write("{\n")
    with pytest.raises(ValueError, match=r"^graphs/g\.jsonl, line 2:"):
        store.builds("g", at)


def test_graph_builds_skip_future_and_older_records_without_stopping(tmp_path):
    store = Store(tmp_path)
    jan, feb, mar = (datetime(2026, m, 1, tzinfo=UTC) for m in (1, 2, 3))
    store.save_graph("g", jan, [edge()])
    store.save_graph("g", feb, [edge(q=1), edge(size=0.4)])
    store.save_graph("g", mar, [edge(method="pcmci")])
    path = tmp_path / "graphs" / "g.jsonl"
    old, first, second, future = path.read_text().splitlines(keepends=True)
    path.write_text(future + first + old + second)
    assert store.builds("g", feb) == {"granger": (feb, [edge(q=1), edge(size=0.4)])}
