"""The regime study's variants and comparisons (#1532)."""

import math
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import regime_study as rs  # noqa: E402
import regime_study_page as rp  # noqa: E402
import regime_study_stats as st  # noqa: E402

from open_familyoffice.rules import spec  # noqa: E402

LONG = {"weights": "equal", "side": "long"}
VIX = {"series": {"dataset": "fred", "symbol": "VIXCLS"}}
GATE = {"lt": {"a": VIX, "b": {"value": {"name": "calm"}}}}


def test_the_variants_gate_scale_and_target_as_set_on_the_issue():
    rule = {"score": {"price": {}}, "when": GATE, "sizing": LONG}
    found = rs.variants(rule, margin=10.0)
    assert set(found) == {"A", "B", "C", "D", "E", "G"}
    assert found["A"] == rule
    assert found["B"]["when"] == {"and": {"of": [GATE, rs._gate()]}}
    assert found["C"]["scale"] == rs.CALM and "scale" not in found["D"]
    assert found["D"]["sizing"] == {
        **LONG,
        "target_volatility": "regime_target",
        "window": "regime_window",
        "leverage": "regime_leverage",
    }
    assert found["E"] == {**found["D"], "scale": rs.CALM}
    assert found["G"]["when"] == rs._gate()
    params = {"calm": 20, **rs.parameters({}, 10.0)}
    assert params["regime_leverage"] == rs.MOST_LEVERAGE
    for r in found.values():
        spec.check(r, params)
    # No outside gate: B gates on the regime alone, and there is no G. Crypto's margin is 1,
    # so D only scales down, and a strategy's own target is kept.
    plain = {"score": {"price": {}}, "sizing": {**LONG, "target_variance": "c", "window": "w"}}
    found = rs.variants(plain, margin=1.0)
    assert "G" not in found and found["B"]["when"] == rs._gate()
    assert found["D"]["sizing"] == plain["sizing"]
    assert rs.parameters({"x": 1}, 1.0)["regime_leverage"] == 1.0
    assert not rs.hand_gated(plain) and rs.hand_gated(rule)


def test_the_measures_on_the_shared_periods():
    assert st.sharpe([0.01], [0.0], 12) != st.sharpe([0.01], [0.0], 12)  # NaN, one period
    assert math.isnan(st.sharpe([0.01, 0.01], [0.0, 0.0], 12))  # no spread
    s = st.sharpe([0.02, 0.0], [0.01, 0.01], 4)
    assert s == pytest.approx(0.0)
    assert st.sharpe([0.03, 0.01], [0.0, 0.0], 4) == pytest.approx(0.02 / 0.0141421356 * 2)
    assert st.drawdown([0.1, -0.5, 0.2]) == pytest.approx(-0.5)
    assert st.drawdown([0.1, 0.1]) == 0.0
    records = {
        "A": {"series": [["2000-01-01", 0.1, 0], ["2000-01-02", 0.2, 0]], "bills": [0.01, 0.02]},
        "B": {"series": [["2000-01-02", 0.3, 0], ["2000-01-03", 0.4, 0]]},
    }
    rows = st.common(records)
    assert rows["A"] == {"times": ["2000-01-02"], "returns": [0.2], "bills": [0.02]}
    assert rows["B"] == {"times": ["2000-01-02"], "returns": [0.3], "bills": [0.0]}
    assert st.common({}) == {}
    assert st.per_year(["2000-01-01", "2001-01-01"]) == pytest.approx(1 / (366 / 365.25))
    assert math.isnan(st.per_year(["2000-01-01", "2000-01-01"]))


def test_by_decade_and_the_bootstrap_interval():
    times = ["1999-06-01", "1999-07-01", "2000-01-01", "2000-02-01", "2010-01-01"]
    a = [0.02, 0.0, 0.03, 0.01, 0.05]
    b = [0.01, 0.0, 0.01, 0.01, 0.0]
    bills = [0.0] * 5
    found = st.by_decade(times, a, b, bills, 12)
    assert set(found) == {"1990s"}  # 2000s: b has no spread. 2010s: one period
    assert found["1990s"] == pytest.approx(
        st.sharpe(a[:2], bills[:2], 12) - st.sharpe(b[:2], bills[:2], 12)
    )
    lo, hi = st.interval([1.0, 2.0, 3.0], draws=500, seed=1)
    assert 1.0 <= lo < 2.0 < hi <= 3.0
    assert st.interval([2.0, 2.0]) == (2.0, 2.0)


def _record(returns, verdict="candidate", times=None):
    times = times or [f"2001-{m:02d}-01" for m in range(1, len(returns) + 1)]
    return {
        "series": [[t, r, 0] for t, r in zip(times, returns, strict=True)],
        "bills": [0.0] * len(returns),
        "verdict": verdict,
        "metrics": {"dsr": 0.9, "turnover": 0.1, "mean gross exposure": 0.5},
    }


# Monthly periods over 1990-2009, so two decades: noise, and the same noise lifted by 1%.
TIMES = [f"{1990 + i // 12}-{i % 12 + 1:02d}-01" for i in range(240)]
NOISE = list(np.random.default_rng(7).normal(0.0, 0.02, len(TIMES)))
LIFTED = [x + 0.01 for x in NOISE]


def test_the_paired_test_finds_a_lift_and_not_noise():
    bills = [0.0] * len(TIMES)
    assert st.paired_p(LIFTED, NOISE, bills, 12, draws=500) < rs.ALPHA
    assert st.paired_p(NOISE, LIFTED, bills, 12, draws=500) > 0.5
    assert st.paired_p(NOISE, NOISE, bills, 12, draws=500) == 1.0  # no difference: never above 0
    assert math.isnan(st.paired_p([0.1, 0.2], [0.0, 0.1], [0.0, 0.0], 12))
    # Without the first year, the lift is still there.
    assert rs._warm(TIMES, LIFTED, NOISE, bills, 12) > 0


def test_compare_and_decide_against_the_volatility_target():
    records = {k: _record(LIFTED if k in "BG" else NOISE, times=TIMES) for k in "ABCDEG"}
    records["X"] = {"error": "no bars"}
    row = rs.compare("s", records)
    assert row["periods"] == len(TIMES) and set(row["variants"]) == set("ABCDEG")
    assert row["failed"] == ["X"]
    assert row["B-D"] > 0 and row["C-D"] == 0.0 and row["G-A"] > 0
    assert row["B-D p"] < rs.ALPHA and set(row["B-D by decade"]) == {"1990s", "2000s"}
    assert row["variants"]["B"]["verdict"] == "candidate"
    assert rs.beats(row, "B") and not rs.beats(row, "C")
    assert rs.decision(row) == "add a regime gate"
    # The largest difference that beats D decides.
    sized = {**row, "E-D": 2 * row["B-D"], "E-D p": 0.0, "E-D by decade": {"2000s": 1.0}}
    assert rs.decision(sized) == "size by regime"
    # A difference above 0 that fails the test is kept by the test, not by the point rule.
    noisy = {**row, "B-D p": 0.2}
    assert rs.decision(noisy) == "keep" and rs.decision(noisy, test=False) == "add a regime gate"
    one_decade = {**row, "B-D by decade": {"1990s": 1.0, "2000s": -1.0}}
    assert not rs.beats(one_decade, "B")
    assert rs.decision({"variants": {}}) == "keep"
    assert rs.compare("s", {"A": {"error": "x"}}) == {
        "strategy": "s",
        "error": "no shared periods",
        "failed": ["A"],
    }
    no_d = rs.compare("s", {"A": _record(NOISE, times=TIMES), "B": _record(NOISE, times=TIMES)})
    assert "B-D" not in no_d and "G-A" not in no_d


def test_the_page_reports_each_difference_and_each_strategy():
    row = rs.compare("s", {k: _record(LIFTED if k == "E" else NOISE, times=TIMES)
                           for k in "ABCDE"})  # fmt: skip
    row["decision"] = rs.decision(row)
    row["point decision"] = rs.decision(row, test=False)
    rows = [row, {"strategy": "t", "error": "no shared periods", "failed": []}]
    text = rp.page(rows)
    assert text.startswith("# Regimes for strategies") and rs.MARKER in text
    assert "| E-D | 1 |" in text and "| `s` | 1990–2009 |" in text
    assert "| `t` | no shared periods |" in text and "size by regime" in text
    assert "| `s` | E | candidate |" in text and "| 2000s |" in text
    # The text above the marker is kept; the default heading isn't added again.
    kept = rp.page(rows, "# Title\n\nFindings.\n")
    assert kept.startswith("# Title\n\nFindings.\n\n" + rs.MARKER)
    assert "Regimes for strategies:" not in kept
    assert rp._fmt(None) == "–" and rp._fmt(math.nan) == "–" and rp._fmt(0.5) == "+0.50"


def test_the_outside_section_goes_above_the_marker_and_is_replaced():
    first = rs.splice(f"# T\n\nFindings.\n\n{rs.MARKER}\n\nTables.\n", "S1\n")
    assert first == f"# T\n\nFindings.\n\nS1\n\n{rs.MARKER}\n\nTables.\n"
    section = f"{rs.OUTSIDE_START}\nnew\n{rs.OUTSIDE_END}\n"
    old = f"# T\n\n{rs.OUTSIDE_START}\nold\n{rs.OUTSIDE_END}\n\n{rs.MARKER}\n\nTables.\n"
    assert rs.splice(old, section) == f"# T\n\n{section}\n{rs.MARKER}\n\nTables.\n"
    assert rs.splice("# T\n\n", "S\n") == "# T\n\nS\n"  # no marker: at the end


def test_the_outside_section_reports_the_runs_and_the_splits():
    row = rs.compare("s", {k: _record(NOISE, times=TIMES) for k in "ABCDE"})
    row["decision"] = rs.decision(row)
    row["point decision"] = rs.decision(row, test=False)
    split = {"strategy": "p", "start": "2024-10-03T00:00:00+00:00",
             "end": "2026-12-08T00:00:00+00:00",
             "conditions": [{"condition": 0, "periods": 3, "held": 2, "mean excess": 0.0002,
                             "sharpe": 1.5, "share": 0.4},
                            {"condition": None, "periods": 1, "held": 0, "mean excess": None,
                             "sharpe": None, "share": 0.0}]}  # fmt: skip
    text = rp.outside([row], [split])
    assert text.startswith(rs.OUTSIDE_START) and text.endswith(rs.OUTSIDE_END + "\n")
    assert "## Strategies outside the study's set (#2345)" in text
    assert "### Each strategy" in text and "\n## Each strategy" not in text
    assert "| `s` | 1990–2009 |" in text and "| `s` | E |" in text
    assert "| `p` | 2024-10-03 to 2026-12-08 | 0 | 3 | 2 | +0.0200% | +1.50 | 40% |" in text
    assert "| `p` | 2024-10-03 to 2026-12-08 | none | 1 | 0 | – | – | 0% |" in text
    assert rp._lower(["## A", "### B", "text ## C"]) == ["### A", "### B", "text ## C"]
