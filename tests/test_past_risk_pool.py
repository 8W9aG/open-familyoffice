"""The four rules of size of the paper on ``eight-sources-past-risk`` (#3755)."""

# Reads data: papers/eight-sources-past-risk, units

import json
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from eight_sources_study import MEMBERS  # noqa: E402
from past_risk_pool import HINDSIGHT, PAST, SIZES_ONLY, WARM_ONLY, Book  # noqa: E402

DAYS = 500  # past the warm-up of 365 days


@pytest.fixture(scope="module")
def book():
    start = datetime(2020, 1, 1, tzinfo=UTC)
    times = [(start + timedelta(days=d)).isoformat() for d in range(DAYS)]
    rng = np.random.default_rng(0)
    runs = {
        s: SimpleNamespace(times=times, returns=list(rng.normal(0.001, 0.01, DAYS)),
                           exposures=[0.05] * DAYS, bills=None)
        for s in MEMBERS
    }  # fmt: skip
    return Book({"replays": runs, "bills": []})


def test_the_two_middle_rules_each_change_one_thing(book):
    rules = book.sizes()
    for s in MEMBERS:
        past, fixed = np.array(rules[PAST][s]), np.array(rules[HINDSIGHT][s])
        wait = past == 0
        assert 365 <= wait.sum() < DAYS and not wait[-1]
        assert len(set(fixed)) == 1 and fixed[0] > 0
        assert (np.array(rules[WARM_ONLY][s]) == np.where(wait, 0, fixed)).all()
        assert (np.array(rules[SIZES_ONLY][s]) == np.where(wait, fixed, past)).all()


def test_a_pool_under_its_budget_is_the_sum_of_its_sized_members(book):
    sizes = {s: [0.5] * DAYS for s in MEMBERS}
    path = book.pool(sizes)
    assert path.scaled == 0 and path.resize_cost == 0
    assert path.returns == pytest.approx(0.5 * sum(book.alone[s] for s in MEMBERS))
    assert path.returns == pytest.approx(sum(path.parts.values()))
    without = book.pool({**sizes, MEMBERS[0]: [0.0] * DAYS})
    assert not without.parts[MEMBERS[0]].any()


def test_the_recorded_split_adds_up_and_the_replay_gives_the_record():
    text = (ROOT / "papers" / "eight-sources-past-risk" / "results.jsonl").read_text()
    rows = [json.loads(line) for line in text.splitlines()]
    splits = [r for r in rows if r["kind"] == "split"]
    assert len(splits) == 10
    for r in splits:
        assert r["warm_up"] + r["sizes"] == pytest.approx(r["gap"])
    own = next(r for r in rows if r["kind"] == "replay" and r["unit"] == "eight-sources-past-risk")
    assert own["shared"] == own["recorded"] == own["periods"] and own["same"] == 1
