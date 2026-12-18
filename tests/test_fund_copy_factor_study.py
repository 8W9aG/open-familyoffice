"""The factor controls of the follower's returns in the fund-copy paper (#3458)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import fund_copy_factor_study as study  # noqa: E402

DAYS = ["2020-01-01", "2020-01-02", "2020-01-03", "2020-01-06"]


def test_cumulate_compounds_from_one():
    assert study.cumulate([0.1, -0.5]) == pytest.approx([1.0, 1.1, 0.55])
    assert study.cumulate([]) == [1.0]


def test_growth_compounds_the_days_after_the_start_up_to_the_end():
    grown = study.cumulate([0.1, 0.2, -0.1, 0.05])
    assert study.growth(DAYS, grown, "2020-01-01", "2020-01-03") == pytest.approx(1.2 * 0.9 - 1)
    assert study.growth(DAYS, grown, "2019-12-31", "2020-01-01") == pytest.approx(0.1)
    assert study.growth(DAYS, grown, "2020-01-03", "2020-01-05") is None  # no factor day
    assert study.growth(DAYS, grown, "2020-01-03", "2020-01-07") is None  # after the last day
    assert study.growth(DAYS, grown, "2020-01-03", "2020-01-06") == pytest.approx(0.05)


def factors(days, columns):
    return {n: (list(days), list(c)) for n, c in zip(study.NAMES, columns, strict=True)}


def test_per_bar_gives_each_factor_over_each_bar():
    columns = [[0.01 * (k + 1)] * 4 for k in range(len(study.NAMES))]
    columns[0] = [0.1, 0.2, -0.1, 0.05]
    got = study.per_bar(["2020-01-01", "2020-01-03", "2020-01-06"], factors(DAYS, columns))
    assert got[0] is None
    assert got[1][0] == pytest.approx(1.2 * 0.9 - 1)  # two factor days in one bar
    assert got[1][1] == pytest.approx(1.02**2 - 1)
    assert got[2][0] == pytest.approx(0.05)
    short = study.per_bar(["2020-01-01", "2020-01-07"], factors(DAYS, columns))
    assert short == [None, None]  # the bar ends after the factors' last day


def test_loadings_recover_the_factors_from_the_past_bars_only():
    rng = np.random.default_rng(7)
    k = len(study.NAMES)
    bars = [None] + [list(rng.normal(0, 0.01, k)) for _ in range(299)]
    truth = np.arange(1, k + 1) / 10
    excess = [None] + [0.001 + float(np.dot(truth, f)) for f in bars[1:]]
    got = study.loadings(excess, bars, 300)
    assert got == pytest.approx(list(truth), abs=1e-9)
    assert study.loadings(excess, bars, 300, window=10, least=5) == pytest.approx(
        list(truth), abs=1e-9
    )
    excess[299] = 5.0  # the bar at ``end`` and after is never read
    assert study.loadings(excess, bars, 299) == pytest.approx(list(truth), abs=1e-9)
    assert study.loadings(excess, bars, 100) is None  # 99 bars: fewer than the 126 it needs
    bars[1:200] = [None] * 199  # bars with no factor are left out
    assert study.loadings(excess, bars, 300, window=252, least=126) is None


def test_monthly_fits_each_month_once_on_the_bars_before_it(monkeypatch):
    seen = []
    monkeypatch.setattr(study, "loadings", lambda e, b, i: seen.append(i) or [float(i)])
    got = study.monthly(["2020-01-30", "2020-01-31", "2020-02-03", "2020-02-04"], [], [])
    assert got == {"2020-01": [0.0], "2020-02": [2.0]}
    assert seen == [0, 2]


def test_excess_of_takes_the_universe_s_move_over_the_same_dates():
    index = {"a": 1.0, "b": 1.1, "c": 1.21}
    got = study.excess_of(["a", "c"], [10.0, 13.0], index)
    assert got == [None, pytest.approx(0.3 - 0.21)]


def grown_of(days, columns):
    return {n: (d, study.cumulate(v)) for n, (d, v) in factors(days, columns).items()}


def test_adjust_takes_each_loading_times_its_factor_over_the_holding():
    days = [f"2020-{m:02d}-{d:02d}" for m in range(1, 13) for d in range(1, 29)][:200]
    columns = [[0.001 * (k + 1)] * len(days) for k in range(len(study.NAMES))]
    grown = grown_of(days, columns)
    betas = [1.0, 0.5, 0.0, 0.0, 0.0, -1.0]
    excess = dict(zip(study.EXCESS, [0.01, 0.02, 0.03, None], strict=True))
    got = study.adjust({"bar": 10, **excess}, days, betas, grown)
    parts = [b * ((1 + 0.001 * (k + 1)) ** 21 - 1) for k, b in enumerate(betas)]
    assert got["a21"] == pytest.approx(0.02 - sum(parts))
    assert got["e21"] == 0.02
    assert got["a126"] is None and got["e126"] is None  # no excess outcome
    assert got["b Mom"] == -1.0
    assert got["c Mom"] is None  # the parts are of the 126-bar outcome only
    full = study.adjust({"bar": 10, **excess, "x126": 0.04}, days, betas, grown)
    parts = [b * ((1 + 0.001 * (k + 1)) ** 126 - 1) for k, b in enumerate(betas)]
    assert full["c Mom"] == pytest.approx(parts[-1])
    assert full["a126"] == pytest.approx(0.04 - sum(parts))
    late = study.adjust({"bar": 10, **excess}, days + ["2021-01-01"] * 200, betas,
                        grown_of(days[:50], [c[:50] for c in columns]))  # fmt: skip
    assert late["a5"] is not None and late["a63"] is None  # the factors end first
    none = study.adjust({"bar": 10, **excess}, days, None, grown)
    assert none["a5"] is None and none["b SMB"] is None


def row(month, net, n, t, a, skilled=False, hashed=False):
    out = {"month": month, "date": f"{month}-15", "net": net, "n": n, "t": t,
           "skilled": skilled, "hashed": hashed}  # fmt: skip
    out |= dict.fromkeys(study.ADJUSTED + study.SAME + study.LOADS + study.PARTS)
    if a is not None:
        out |= dict.fromkeys(study.ADJUSTED + study.SAME + study.LOADS + study.PARTS, a)
    return out


def test_experiments_give_the_sample_each_group_and_the_persistence():
    rows = [row("2020-01", 1.0, 9, t, 0.01 * t, skilled=t > 3, hashed=t == 1)
            for t in range(10)]  # fmt: skip
    rows += [row("2020-02", -1.0, 9, t, 0.02) for t in range(5)]
    rows += [row("2020-03", 1.0, 2, 0.0, None)]
    got = study.experiments(rows, least=5)
    sample = got[0]
    assert sample["events"] == 16 and sample["opened"] == 11
    assert sample["with loadings"] == 15 and sample["last factor"] == "2020-02-15"
    follow = {g["group"]: g for g in got if g["experiment"] == "factor follow"}
    assert list(follow) == ["all opened", "eligible", "skilled", "hashed"]
    assert follow["all opened"]["a63"]["n"] == 1  # one month with an outcome
    assert follow["all opened"]["a63"]["purchases"] == 10
    assert follow["skilled"]["a63"]["mean"] == pytest.approx(0.01 * (4 + 9) / 2)
    assert follow["hashed"]["b Mom"]["mean"] == pytest.approx(0.01)
    persistence = got[-1]
    assert persistence["outcome"] == "signed adjusted, 63 bars"
    assert persistence["quintiles"][0]["mean"] == pytest.approx((0.0 + 0.01 - 0.02) / 3)
