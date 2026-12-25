"""A strategy's source dates, and the backtest split at them (#1342)."""

# Reads data: backtests, site, units

import importlib
import json
import math
import re
import sys
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

import pytest

from open_familyoffice import backtests, units
from open_familyoffice.evaluation import out_of_sample
from open_familyoffice.evaluation.evaluation import WARNING
from open_familyoffice.evaluation.harness import Settings, evaluate
from open_familyoffice.evaluation.out_of_sample import (
    MIN_PERIODS,
    NAME,
    SECTION,
    check,
    heading,
    split,
    table,
)
from open_familyoffice.evaluation.source_dates import PUBLICATION, SAMPLE_END, Source, parse
from open_familyoffice.evaluation.stats.metrics import eta, lag1
from open_familyoffice.fields import RegistryError
from open_familyoffice.site.labels import rounded
from open_familyoffice.units import Source as Series
from tests.test_harness import AT, FREE, _hold, _registry, _walk
from tests.test_units import root  # noqa: F401  (a fixture)

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
backtest = importlib.import_module("backtest")
REGISTRY = units.load()
P = Path("s.yaml")


def _rows(n, start=2000, step=0.01, bench=0.0):
    """``n`` yearly rows from ``start``, the strategy alternating ±``step`` around 0.01."""
    return [(f"{start + i}-06-30T00:00:00+00:00", 0.01 + (step if i % 2 else -step), bench)
            for i in range(n)]  # fmt: skip


# The source block


def test_a_year_is_its_last_day_and_a_date_is_kept():
    s = parse(P, {"cite": "A (2015)", "sample_end": 2011, "published": date(2015, 3, 1)})
    assert s == Source("A (2015)", date(2011, 12, 31), date(2015, 3, 1))
    assert s.split == (date(2011, 12, 31), SAMPLE_END)
    text = parse(P, {"cite": "A", "sample_end": "2011-03-31"})
    assert text.sample_end == date(2011, 3, 31) and text.published is None


def test_with_no_sample_end_the_split_is_at_publication():
    s = parse(P, {"cite": "A (2015)", "published": 2015})
    assert s.split == (date(2015, 12, 31), PUBLICATION)


def test_no_block_is_no_source():
    assert parse(P, None) is None


@pytest.mark.parametrize(
    ("block", "message"),
    [
        ({"published": 2015}, "missing cite"),
        ({"cite": " ", "published": 2015}, "source.cite must name the source"),
        ({"cite": 7, "published": 2015}, "source.cite must name the source"),
        ({"cite": "A"}, "needs a sample_end, a published date or both"),
        ({"cite": "A", "published": "soon"}, "source.published 'soon' is not a year or a date"),
        ({"cite": "A", "published": True}, "source.published True is not a year or a date"),
        ({"cite": "A", "published": 0}, "source.published 0 is not a year or a date"),
        ({"cite": "A", "sample_end": datetime(2011, 1, 1)}, "source.sample_end datetime"),
        ({"cite": "A", "sample_end": 2016, "published": 2015},
         "sample_end 2016-12-31 is after published 2015-12-31"),
        ({"cite": "A", "published": 2015, "doi": "x"}, "unknown doi"),
    ],
)  # fmt: skip
def test_a_bad_block_is_refused_with_its_reason(block, message):
    with pytest.raises(RegistryError, match=re.escape(message)):
        parse(P, block)


def test_a_sample_end_on_the_publication_day_is_allowed():
    assert parse(P, {"cite": "A", "sample_end": 2015, "published": 2015}).split[1] == SAMPLE_END


def test_the_registry_reads_each_strategy_s_source():
    s = REGISTRY.strategies["fomc-cycle-even-weeks"].source
    assert s.split == (date(2016, 12, 31), SAMPLE_END)
    assert REGISTRY.strategies["bitcoin-attention"].source.split == (date(2021, 12, 31),
                                                                     PUBLICATION)  # fmt: skip
    assert REGISTRY.strategies["crypto-momentum"].source is None  # its write-up gives no date


# The split


def test_the_split_counts_each_side_and_reads_both_sharpe_ratios():
    rows = _rows(10, step=0.01, bench=0.005)
    found = split(Source("A", published=date(2004, 12, 31)), rows)
    assert (found["cite"], found["split"], found["at"]) == ("A", "2004-12-31", PUBLICATION)
    assert found["before"]["periods"] == 5 and found["after"]["periods"] == 5
    assert found["minimum"] == MIN_PERIODS and found["too short"] is True
    # Yearly rows: 10 periods in 9 years. Each ratio is scaled by η(10/9) at the side's own
    # lag-1 autocorrelation (#2745).
    after = [0.02, 0.0, 0.02, 0.0, 0.02]
    scale = eta(10 / ((datetime(2009, 6, 30) - datetime(2000, 6, 30)).days / 365.25), lag1(after))
    assert lag1(after) < 0 and scale > math.sqrt(10 / 9)
    assert found["after"]["sharpe"] == pytest.approx(
        sum(after) / 5 / math.sqrt(sum((a - 0.012) ** 2 for a in after) / 5) * scale
    )
    assert found["after"]["benchmark sharpe"] is None  # a constant benchmark has no ratio
    assert found["after"]["mean excess"] == pytest.approx(0.012 - 0.005)
    assert found["before"]["mean excess"] == pytest.approx(0.008 - 0.005)


def test_a_period_ending_on_the_split_day_is_before_it():
    rows = [("2004-12-31T23:00:00+00:00", 0.01, 0.0), ("2005-01-01T00:00:00+00:00", 0.02, 0.0)]
    found = split(Source("A", published=date(2004, 12, 31)), rows)
    assert found["before"]["periods"] == 1 and found["after"]["periods"] == 1


def test_enough_periods_after_the_date_is_judged():
    rows = _rows(MIN_PERIODS + 1, start=1900)
    found = split(Source("A", sample_end=date(1900, 12, 31)), rows)
    assert found["after"]["periods"] == MIN_PERIODS and found["too short"] is False
    one_fewer = split(Source("A", sample_end=date(1901, 12, 31)), rows)
    assert one_fewer["too short"] is True


def test_a_split_after_the_run_has_nothing_after_it():
    found = split(Source("A", published=date(2030, 12, 31)), _rows(3))
    assert found["after"] == {"periods": 0, "sharpe": None, "benchmark sharpe": None,
                              "mean excess": None}  # fmt: skip
    assert found["before"]["periods"] == 3 and found["too short"] is True


def test_one_period_is_not_annualised():
    found = split(Source("A", published=date(1990, 12, 31)), _rows(1))
    assert found["after"]["periods"] == 1 and found["after"]["sharpe"] is None


def test_a_run_inside_one_day_is_scaled_by_one():
    rows = [("2020-01-02T10:00:00+00:00", 0.01, 0.0), ("2020-01-02T11:00:00+00:00", 0.03, 0.0)]
    found = split(Source("A", published=date(2019, 12, 31)), rows)
    assert found["after"]["sharpe"] == pytest.approx(2.0)  # 0.02 / 0.01, not annualised


# The check


def _judged(excess):
    rows = _rows(MIN_PERIODS + 2, start=1900, bench=0.01 - excess)
    return split(Source("A (1901)", published=date(1901, 12, 31)), rows)


def test_the_check_passes_on_a_positive_excess_after_the_date():
    c = check(_judged(0.001))
    assert c.name == NAME and c.passed
    assert c.reason == (f"{WARNING} (#1342): {MIN_PERIODS} periods after the publication of "
                        "A (1901), 1901-12-31: Sharpe ratio +1.03 against the benchmark's —, "
                        "mean excess +0.100% a period")  # fmt: skip


def test_the_check_warns_on_a_negative_or_zero_excess():
    assert not check(_judged(-0.001)).passed
    assert "mean excess -0.100% a period" in check(_judged(-0.001)).reason
    assert not check(_judged(0.0)).passed


def test_a_short_side_is_too_short_to_judge_and_passes():
    c = check(split(Source("A", published=date(2004, 12, 31)), _rows(10)))
    assert c.passed
    assert c.reason.endswith(f"5 periods after the publication of A, 2004-12-31, too short to "
                             f"judge, under the {MIN_PERIODS} needed")  # fmt: skip


# The table and the heading


def test_the_table_formats_each_side_and_marks_a_missing_value():
    found = split(Source("A", published=date(2004, 12, 31)), _rows(10, bench=0.005))
    rows = table(found)
    assert [r[0] for r in rows] == [label for label, _ in out_of_sample.ROWS.values()]
    assert rows[0] == ("Periods", "5", "5")
    assert rows[2] == ("The benchmark's Sharpe ratio", "—", "—")
    assert rows[3] == ("Mean excess over the benchmark, a period", "+0.300%", "+0.700%")
    assert rows[1][2] == f"{found['after']['sharpe']:+.2f}"


def test_the_heading_says_when_the_side_after_is_too_short():
    found = split(Source("A", sample_end=date(2004, 12, 31)), _rows(10))
    assert heading(found) == (f"Split at the sample end of A, 2004-12-31: too short to judge "
                              f"after it, under {MIN_PERIODS} periods")  # fmt: skip
    assert heading(found | {"too short": False}) == "Split at the sample end of A, 2004-12-31"


# The harness


def test_the_harness_warns_on_a_strategy_with_a_source_only():
    reg, s = _registry(["AAA"])
    records = {Series("prices", "AAA"): _walk(60, seed=1)}
    plain = evaluate(reg, records, s, _hold, AT, Settings(FREE))
    assert NAME not in {c.name for c in plain.checks}
    cited = replace(s, source=Source("A (2020)", published=date(2020, 1, 31)))
    e = evaluate(reg, records, cited, _hold, AT, Settings(FREE))
    found = [c for c in e.checks if c.name == NAME]
    assert len(found) == 1 and found[0].passed  # too short to judge: under 36 periods
    assert "periods after the publication of A (2020), 2020-01-31, too short" in found[0].reason
    assert e.verdict == plain.verdict  # a warning: the verdict is the same
    assert {c.name for c in plain.checks} <= {c.name for c in e.checks}  # it adds, not replaces


# The record


def _record(unit, rows):
    checks = [{"name": "look-ahead oracle", "passed": True, "reason": "caught"}]
    result = {"series": rows, "verdict": "rejected", "checks": checks, "metrics": {}}
    return backtest.record(unit, result, datetime(2026, 12, 2, tzinfo=UTC))


def test_a_record_of_a_strategy_with_a_source_keeps_the_split_and_its_check():
    unit = replace(REGISTRY.strategies["spy-intraday-momentum"],
                   source=Source("A", published=date(2004, 12, 31)))  # fmt: skip
    kept = _record(unit, [list(r) for r in _rows(10)])
    assert kept[SECTION] == split(unit.source, kept["series"])
    assert [c["name"] for c in kept["checks"]] == ["look-ahead oracle", NAME]
    assert list(kept)[-1] == "series"  # dumps writes the series last
    again = backtests.with_split(kept, unit)  # a second split replaces the check, not adds one
    assert again == kept


def test_a_record_of_a_strategy_with_no_source_has_neither():
    unit = REGISTRY.strategies["spy-intraday-momentum"]
    assert unit.source is None
    kept = _record(unit, [list(r) for r in _rows(3)])
    assert SECTION not in kept and [c["name"] for c in kept["checks"]] == ["look-ahead oracle"]
    cited = replace(unit, source=Source("A", published=date(2001, 12, 31)))
    stale = backtests.with_split(kept, cited)
    assert backtests.with_split(stale, unit) == kept  # a removed source takes both away


def test_the_page_reads_the_split_from_the_record():
    unit = replace(REGISTRY.strategies["spy-intraday-momentum"],
                   source=Source("A", published=date(2004, 12, 31)))  # fmt: skip
    kept = _record(unit, [list(r) for r in _rows(10)])
    shown = backtests.Recorded(kept, True).out_of_sample
    assert shown == {"heading": heading(kept[SECTION]), "rows": table(kept[SECTION])}
    assert backtests.Recorded({}, True).out_of_sample is None


def test_split_only_rewrites_the_record_with_no_new_run(tmp_path):
    unit = replace(REGISTRY.strategies["spy-intraday-momentum"],
                   source=Source("A", published=date(2004, 12, 31)))  # fmt: skip
    plain = _record(replace(unit, source=None), [list(r) for r in _rows(10)])
    (tmp_path / f"{unit.id}.json").write_text(backtests.dumps(plain))
    kept = backtest.split_only(unit, tmp_path)
    # A record's summary can hold NaN, which is not equal to itself, so compare the text.
    assert backtests.dumps(kept) == backtests.dumps(_record(unit, plain["series"]))
    assert (tmp_path / f"{unit.id}.json").read_text() == backtests.dumps(kept)
    with pytest.raises(SystemExit, match="has no backtest to split"):
        backtest.split_only(replace(unit, id="none"), tmp_path)


def test_the_script_prints_the_split_as_a_table():
    unit = replace(REGISTRY.strategies["spy-intraday-momentum"],
                   source=Source("A", published=date(2004, 12, 31)))  # fmt: skip
    kept = _record(unit, [list(r) for r in _rows(10)])
    lines = backtest.split_table(kept).splitlines()
    assert lines[0] == heading(kept[SECTION])
    assert lines[2] == "| Metric | To 2004-12-31 | After it |"
    assert lines[4] == "| Periods | 5 | 5 |"
    assert backtest.split_table({}) is None


@pytest.mark.parametrize("strategy", sorted(s.id for s in REGISTRY.strategies.values()
                                            if s.source is not None))  # fmt: skip
def test_every_record_holds_the_split_that_its_series_and_source_give(strategy):
    unit = REGISTRY.strategies[strategy]
    kept = json.loads((backtests.BACKTESTS / f"{strategy}.json").read_text())
    run = f"uv run python scripts/backtest.py {strategy} --split-only"
    found = rounded(split(unit.source, kept["series"]))  # as the record's file holds it (#3211)
    assert kept.get(SECTION) == json.loads(json.dumps(found)), (
        f"{strategy}'s record lacks the split at its source's date: run `{run}`"
    )
    assert [c for c in kept["checks"] if c["name"] == NAME], f"run `{run}`"


def test_split_report_prints_the_table_or_says_there_is_no_source(tmp_path):
    for strategy in ("fomc-cycle-even-weeks", "crypto-momentum"):
        (tmp_path / f"{strategy}.json").write_text(
            (backtests.BACKTESTS / f"{strategy}.json").read_text()
        )
    shown = backtest.split_report("fomc-cycle-even-weeks", tmp_path)
    assert shown.startswith("Split at the sample end of Cieslak, Morse and Vissing-Jorgensen")
    assert backtest.split_report("crypto-momentum", tmp_path) == (
        "crypto-momentum names no source: no split"
    )


def test_the_strategy_page_shows_the_split(root, tmp_path):  # noqa: F811
    from labinacan.site import build as site_build

    from open_familyoffice.site import site

    unit = replace(units.load(root).strategies["pair"],
                   source=Source("A", published=date(2004, 12, 31)))  # fmt: skip
    folder = tmp_path / "backtests"
    folder.mkdir()
    (folder / "pair.json").write_text(
        backtests.dumps(_record(unit, [list(r) for r in _rows(10, step=0.02)]))
    )
    out = tmp_path / "dist"
    templates = ROOT / "templates"
    site_build.build(out, templates=templates,
                     sections=(site.units_section(root, backtests=folder),))  # fmt: skip
    page = (out / "strategies" / "pair.html").read_text()
    assert "After the source's date</h2>" in page
    assert "Split at the publication of A, 2004-12-31: too short to judge" in page
    assert "Mean excess over the benchmark, a period" in page and "+1.400%" in page
    plain = (out / "strategies" / "hold-a.html").read_text()
    assert "Split at the" not in plain
