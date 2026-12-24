"""``scripts/factor_records.py``: each record's fits from its series, with no new run (#1842)."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import factor_records as fr  # noqa: E402

from open_familyoffice.backtests import BILLS, SERIES  # noqa: E402
from open_familyoffice.evaluation import factors  # noqa: E402
from tests.test_factors import AT, world  # noqa: E402


def _record(n=200, bills=True):
    """A record of the factor world's run: its ends, its returns plus the bills, and a benchmark."""
    run, times, records, y, _ = world(n=n)
    paid = [0.0001] * n if bills else [0.0] * n
    rows = [[t.isoformat(), r + b, 0.0] for t, r, b in zip(times[1:], y, paid, strict=True)]
    record = {"strategy": "x", SERIES: rows, **({BILLS: paid} if bills else {})}
    return record, times, y, records


def test_a_record_is_fitted_on_its_series_over_its_bills_without_its_first_period():
    record, times, y, lines = _record()
    kept = fr.refit(record, lines, AT)[factors.FACTORS]
    want = factors.recorded(factors.fits(times[1:], y[1:], lines, AT))
    assert kept == want and kept["FF5 + momentum"]["periods"] == 199
    assert fr.refit(_record(bills=False)[0], lines, AT)[factors.FACTORS] == want


def test_a_record_with_no_fit_loses_an_old_one():
    record, _, _, lines = _record(n=10)
    old = record | {factors.FACTORS: {"Carhart": {}}}
    assert factors.FACTORS not in fr.refit(old, lines, AT)
    one = record | {SERIES: record[SERIES][:1], BILLS: record[BILLS][:1]}
    assert factors.FACTORS not in fr.refit(one, lines, AT)


def test_every_record_is_fitted_and_only_a_changed_one_is_written(tmp_path):
    record, _, _, lines = _record()
    folder = tmp_path / "backtests"
    folder.mkdir()
    (folder / "x.json").write_text(json.dumps(record))

    class Lines:  # a store with the factors' lines
        def records(self, source):
            return lines.get(source, [])

    written = fr.refit_all([folder], Lines(), AT)
    assert written == [str(folder / "x.json")]
    assert factors.FACTORS in json.loads((folder / "x.json").read_text())
    assert fr.refit_all([folder], Lines(), AT) == []  # no change: nothing written
