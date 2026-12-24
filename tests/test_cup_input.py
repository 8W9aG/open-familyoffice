"""The ``cup`` input: a national team's cup matches on a ticker's bars (#1912)."""

import re
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from open_familyoffice import fields, strategies, units
from open_familyoffice.data.macro import gdelt
from open_familyoffice.data.markets import cups
from open_familyoffice.rules import cup_reads, expr, spec
from open_familyoffice.rules.interpreter import Context, interpret, value
from open_familyoffice.store.store import KNOWN, Bar
from open_familyoffice.strategies import own
from open_familyoffice.units import Dataset, Registry, RegistryError, Source, Strategy, Ticker
from tests.test_units import root  # noqa: F401  (root is a fixture)

DAY = timedelta(days=1)
PX = {t: Source("prices", t) for t in ("EWG", "EWY", "SPY")}
TEAMS = {"EWG": "Germany", "EWY": "South Korea", "SPY": None}
GERMANY = Source(cups.DATASET, "Germany")
PLAYS, LOSS = {"cup": {"field": "plays"}}, {"cup": {"field": "loss"}}
MONDAY = datetime(2024, 6, 17, 4, tzinfo=UTC)  # 00:00 in New York: a US fund's daily bar


def _registry(strategies_=None):
    """Three funds: Germany's, South Korea's and one with no team."""
    datasets = {name: Dataset(name, "N", "d", "p", "u", "free", ("daily",), "free", "raw")
                for name in ("prices", cups.DATASET)}  # fmt: skip
    tickers = {t: Ticker(t, t, "equities", "NYSE", True, "USD", (PX[t],), team=TEAMS[t])
               for t in TEAMS}  # fmt: skip
    return Registry(datasets, tickers, strategies_ or {}, {})


def _closes(days):
    """Daily closes on the weekdays of ``days`` days from Monday 17 June 2024."""
    out = [MONDAY + i * DAY for i in range(days)]
    return [Bar(t.isoformat(), {"Close": 10.0}) for t in out if t.weekday() < 5]


def _line(day, announced, known=None, result=None):
    """A match's line on its date: its fixture, or with ``result`` its result."""
    values = {KNOWN: announced.timestamp(), cups.ANNOUNCED: announced.timestamp(),
              cups.ELIMINATION: 0.0}  # fmt: skip
    if result is not None:
        values |= {KNOWN: known.timestamp(), cups.RESULT: result}
    return Bar(datetime.combine(day, cups.NOON).isoformat(), values)


def _ctx(series, now, history=None):
    """A reading of EWG at ``now``."""
    data = strategies.Data(_registry(), series)
    return Context(data, ("EWG",), {}, "EWG", now, history={} if history is None else history)


def test_cup_parses_and_checks_its_field():
    assert expr.parse("cup(plays)") == PLAYS
    assert spec.uses(LOSS, "cup")
    rule = {"score": PLAYS, "sizing": {"weights": "equal", "side": "long"}}
    assert spec.check(rule, {}) == rule
    with pytest.raises(spec.SpecError, match="cup.field: one of plays, loss"):
        spec.check({**rule, "score": {"cup": {"field": "win"}}}, {})


def test_the_next_weekday_skips_the_weekend():
    friday = date(2024, 6, 21)
    assert [cup_reads.next_weekday(friday + i * DAY).isoformat() for i in range(4)] == [
        "2024-06-24", "2024-06-24", "2024-06-24", "2024-06-25"]  # fmt: skip


def test_plays_holds_the_bar_before_each_match_s_next_weekday():
    early = MONDAY - 30 * DAY
    lines = [_line(date(2024, 6, 19), early),  # a Wednesday: Wednesday's bar
             _line(date(2024, 6, 23), early),  # a Sunday: Friday's bar
             _line(date(2024, 6, 26), MONDAY + 9 * DAY + timedelta(hours=2)),  # public late
             _line(date(2024, 6, 27), MONDAY + 10 * DAY)]  # fmt: skip
    series = {PX["EWG"]: _closes(11), GERMANY: lines}
    # The bars of 17 to 21 June and 24 to 27 June. 26 June's fixture is public after the
    # bar of 26 June starts, so that bar doesn't hold it. 27 June's is public at its bar.
    ctx = _ctx(series, MONDAY + 11 * DAY)
    assert cup_reads.on_bars(ctx, "plays") == [0.0, 0.0, 1.0, 0.0, 1.0, 0.0, 0.0, 0.0, 1.0]
    assert value(PLAYS, ctx, 0) == 1.0 and value(PLAYS, ctx, 1) == 0.0
    # The newest bar reads at the time of the reading: 26 June's fixture is public by 06:00.
    late = _ctx({**series, PX["EWG"]: _closes(10)}, MONDAY + 9 * DAY + timedelta(hours=2))
    assert cup_reads.on_bars(late, "plays")[-1] == 1.0
    # A fixture of the day before the bar's date doesn't count.
    assert cup_reads._plays(MONDAY.timestamp(), date(2024, 6, 20), [(date(2024, 6, 19), 0.0)]) == 0


def test_loss_counts_once_at_the_first_bar_that_can_see_it():
    early = MONDAY - 30 * DAY
    lines = [
        _line(date(2024, 6, 19), early, MONDAY + 3 * DAY - timedelta(hours=3), cups.LOSS),
        _line(date(2024, 6, 21), early, MONDAY + 4 * DAY - timedelta(hours=3), cups.WIN),
        _line(date(2024, 6, 24), early, MONDAY + 7 * DAY + timedelta(hours=1), cups.LOSS),
    ]
    series = {PX["EWG"]: _closes(8), GERMANY: lines}
    # 19 June's loss is public at 01:00 UTC on 20 June: the bar of 20 June. A win counts not.
    ctx = _ctx(series, MONDAY + 7 * DAY + timedelta(minutes=30))
    assert cup_reads.on_bars(ctx, "loss") == [0.0, 0.0, 0.0, 1.0, 0.0, 0.0]
    # 24 June's loss is public after the newest bar's time. A reading after it sees it there.
    later = _ctx(series, MONDAY + 7 * DAY + timedelta(hours=2))
    assert cup_reads.on_bars(later, "loss") == [0.0, 0.0, 0.0, 1.0, 0.0, 1.0]
    # A loss public before the first bar counts at no bar, also when the first bar is the
    # newest and reads later.
    old = [_line(date(2024, 6, 1), early, MONDAY - 9 * DAY, cups.LOSS)]
    assert cup_reads.on_bars(_ctx({PX["EWG"]: _closes(3), GERMANY: old}, MONDAY + 3 * DAY),
                             "loss") == [0.0, 0.0, 0.0]  # fmt: skip
    assert cup_reads.on_bars(_ctx({PX["EWG"]: _closes(1), GERMANY: old}, MONDAY + DAY),
                             "loss") == [0.0]  # fmt: skip
    after = [_line(date(2024, 6, 16), early, MONDAY + timedelta(hours=2), cups.LOSS)]
    assert cup_reads.on_bars(_ctx({PX["EWG"]: _closes(1), GERMANY: after}, MONDAY + DAY),
                             "loss") == [1.0]  # fmt: skip
    # A loss public exactly at a bar's time shows at that bar, not the next.
    exact = [_line(date(2024, 6, 17), early, MONDAY + DAY, cups.LOSS)]
    assert cup_reads.on_bars(_ctx({PX["EWG"]: _closes(3), GERMANY: exact}, MONDAY + 3 * DAY),
                             "loss") == [0.0, 1.0, 0.0]  # fmt: skip


def test_a_ticker_with_no_team_or_no_bars_reads_zero_at_each_bar():
    data = strategies.Data(_registry(), {PX["SPY"]: _closes(3)})
    ctx = Context(data, ("SPY",), {}, "SPY", MONDAY + 3 * DAY)
    assert cup_reads.on_bars(ctx, "plays") == [0.0, 0.0, 0.0]
    assert _ctx({PX["EWG"]: []}, MONDAY).input("cup", {"field": "loss"}) == ([], 0)
    assert _ctx({PX["EWG"]: _closes(2)}, MONDAY + 2 * DAY).input("cup", {"field": "plays"}) == (
        [0.0, 0.0], 2)  # fmt: skip


def test_the_reading_keeps_the_values_of_the_bars_before_its_newest():
    early = MONDAY - 30 * DAY
    lines = [_line(date(2024, 6, 19), early)]
    history: dict = {}
    closes = _closes(5)
    cup_reads.on_bars(_ctx({PX["EWG"]: closes[:2], GERMANY: lines}, MONDAY + 2 * DAY, history),
                      "plays")  # fmt: skip
    kept = history["cup", "EWG", "plays"]
    assert kept.values == [0.0] and len(kept.stamps) == 1
    # A later reading adds the new bars only: a kept value is not worked out again.
    kept.values[0] = 7.0
    found = cup_reads.on_bars(_ctx({PX["EWG"]: closes, GERMANY: lines}, MONDAY + 5 * DAY,
                                   history), "plays")  # fmt: skip
    assert found == [7.0, 0.0, 1.0, 0.0, 0.0] and history["cup", "EWG", "plays"] is kept
    # Other bars, as when the feed rebuilds its view, start the work again.
    moved = [Bar((MONDAY + DAY).isoformat(), {"Close": 1.0}), *closes[2:]]
    again = cup_reads.on_bars(_ctx({PX["EWG"]: moved, GERMANY: lines}, MONDAY + 5 * DAY,
                                   history), "plays")  # fmt: skip
    assert again == [0.0, 1.0, 0.0, 0.0] and history["cup", "EWG", "plays"] is not kept


def test_a_rule_shorts_the_session_after_each_match():
    early = MONDAY - 30 * DAY
    lines = [_line(date(2024, 6, 19), early)]
    parameters = {"zero": 0}
    rule = spec.check(expr.compile_rule({
        "score": "difference($zero, price)", "when": "cup(plays) > $zero",
        "sizing": {"weights": "equal", "side": "sign"}}), parameters)  # fmt: skip
    held = interpret(rule, ("EWG", "SPY"), parameters)

    def at(days):  # the targets at the start of the day-th bar's day, as a backtest reads
        data = strategies.Data(_registry(), {PX["EWG"]: _closes(days), GERMANY: lines,
                                             PX["SPY"]: _closes(days)})  # fmt: skip
        return held(data, MONDAY + (days - 1) * DAY)

    assert at(2) == {}
    assert at(3) == {"EWG": -1.0}  # Wednesday 19 June: short to Thursday's close
    assert at(4) == {}


def test_a_rule_that_reads_cup_pulls_each_team_s_series():
    rule = {"score": PLAYS, "sizing": {"weights": "equal", "side": "long"}}
    strategy = Strategy("s", "S", "d", "daily", "prelive", ("EWG", "EWY", "SPY"), (), {}, rule=rule)
    registry = _registry({"s": strategy})
    assert set(own.filed(registry, strategy)) == {GERMANY, Source(cups.DATASET, "South_Korea")}
    plain = Strategy(
        "p",
        "P",
        "d",
        "daily",
        "prelive",
        ("EWG",),
        (),
        {},
        rule={"score": {"price": {}}, "sizing": {"weights": "equal", "side": "long"}},
    )
    assert own.filed(_registry({"p": plain}), plain) == []


def test_a_ticker_s_team_is_a_name():
    path = Path("registry/tickers/EWG.yaml")
    assert fields.team(path, " South Korea ") == "South Korea"
    for bad in ("  ", 3, None):
        with pytest.raises(RegistryError, match="team .* must be a national team's name"):
            fields.team(path, bad)


def test_a_reading_before_the_newest_bar_s_time_reads_that_bar_at_its_own_time():
    lines = [_line(date(2024, 6, 18), MONDAY + DAY + timedelta(hours=1))]
    # The newest bar is 18 June's, and its fixture is public an hour after the bar starts.
    early = _ctx({PX["EWG"]: _closes(2), GERMANY: lines}, MONDAY + DAY - timedelta(hours=1))
    assert cup_reads.on_bars(early, "plays") == [0.0, 0.0]
    exact = [_line(date(2024, 6, 18), MONDAY + DAY)]
    on_time = _ctx({PX["EWG"]: _closes(2), GERMANY: exact}, MONDAY + DAY - timedelta(hours=1))
    assert cup_reads.on_bars(on_time, "plays") == [0.0, 1.0]
    assert cup_reads.on_bars(_ctx({PX["EWG"]: _closes(1), GERMANY: exact}, MONDAY), "plays") == [
        0.0
    ]


def test_a_rule_that_reads_views_and_emotion_and_cup_pulls_each_series():
    rule = {"score": {"views": {}}, "when": {"gt": {"a": {"emotion": {"name": "fear"}},
                                                    "b": PLAYS}},
            "sizing": {"weights": "equal", "side": "long"}}  # fmt: skip
    strategy = Strategy("s", "S", "d", "daily", "prelive", ("EWG",), (), {}, rule=rule)
    registry = _registry({"s": strategy})
    registry.tickers["EWG"].wikipedia = "IShares"
    assert own.filed(registry, strategy) == [Source("wikipedia-pageviews", "IShares"),
                                             Source(gdelt.DATASET, "EWG"), GERMANY]  # fmt: skip


def test_a_ticker_file_names_its_team(root):  # noqa: F811
    path = root / "tickers" / "AAA.yaml"
    path.write_text(path.read_text() + "team: South Korea\n")
    registry = units.load(root)
    assert registry.tickers["AAA"].team == "South Korea"
    assert registry.tickers["BBB"].team is None
    path.write_text(path.read_text().replace("team: South Korea", "team: 3"))
    with pytest.raises(RegistryError, match=re.escape(f"{path}: team 3 must be")):
        units.load(root)
