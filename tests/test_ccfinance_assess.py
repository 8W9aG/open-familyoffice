"""The measurement of the CCFinance news archive (#3868)."""

# Reads data: docs/analyses/ccfinance-labels.jsonl, docs/analyses/ccfinance.jsonl

import json
import sys
from datetime import date
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import ccfinance_assess as c  # noqa: E402

CHANGES = """{| class="wikitable" id="old"
|-
|| January 1, 2020 || X || [[X]] || OLD || [[Old]] || Before the table.
|}
{| class="wikitable sortable" id="changes"
|-
! Effective Date
|-
|| November 21, 2019
|| NOW
|| [[ServiceNow]]
|| CELG
|| [[Celgene Corporation|Celgene]]
|| [[Bristol-Myers Squibb]] acquired Celgene.<ref name="a">x || y</ref>
|| <ref name="b"/>
|-
|| April 30, 2026 || A || [[A]] || LAST || [[Last]] || Market cap.
|-
|| May 1, 2026 || A || [[A]] || LATE || [[Late]] || Market cap.
|-
|| January 1, 2017 || A || [[A]] || FIRST || [[First]] || Market cap.
|-
|| December 31, 2016 || A || [[A]] || EARLY || [[Early]] || Market cap.
|-
|| June 1, 2018 || A || [[A]] || || || Only an addition.
|-
|| June 2, 2018 || A
|}
|-
|| June 3, 2018 || A || [[A]] || AFTER || [[After]] || After the table.
"""


def test_plain_drops_references_and_link_marks() -> None:
    assert c.plain(' [[A Co|A]] and [[B]]<ref name="x"/> <ref>\n[[C]]</ref>') == "A and B"


def test_a_literal_keeps_its_quotes_inside() -> None:
    assert c.literal("https://a/b?c=*") == "'https://a/b?c=*'"
    assert c.literal("a') --") == "'a'') --'"


def test_a_shard_has_a_plain_file_name() -> None:
    assert c.shard("data/part-00001.parquet") == "part-00001.parquet"
    for bad in ("data/a'b.parquet", "data/..", "data/a.csv", "data/a.parquet\n"):
        with pytest.raises(ValueError, match="not a shard"):
            c.shard(bad)


def test_removals_keep_the_span_and_skip_additions_and_other_tables() -> None:
    found = c.removals(CHANGES)
    assert [r["ticker"] for r in found] == ["CELG", "LAST", "FIRST"]
    assert found[0]["left"] == "2019-11-21" and found[0]["name"] == "Celgene"
    assert found[0]["why"].startswith("Bristol-Myers Squibb acquired Celgene.")
    assert c.removals(CHANGES, first=date(2026, 5, 1), last=date(2026, 5, 1))[0]["ticker"] == "LATE"


def test_member_ciks_read_only_the_members_table() -> None:
    text = (
        '0000000001 id="constituents"\n|| 0000066740\n|| 0001551152 \n|| 0000066740\n|}\n0000000002'
    )
    assert c.member_ciks(text) == [66740, 1551152]


def test_agreement_counts_absent_days_as_zero() -> None:
    days = ["2023-01-01", "2023-01-02", "2023-01-03", "2023-01-04"]
    found = c.agreement({days[0]: 1, days[1]: 5, "2022-01-01": 9}, {days[1]: 7.0, days[0]: 2.0,
                        days[2]: 1.0}, days)  # fmt: skip
    assert found["articles"] == 6 and found["gdelt"] == 10
    assert found["days"] == 0.5 and found["gdelt_days"] == 0.75
    assert found["rank_correlation"] == pytest.approx(0.949)


@pytest.mark.parametrize(("theirs", "ours"), [({}, {"a": 1.0}), ({"a": 1}, {})])
def test_agreement_has_no_correlation_when_one_side_never_changes(theirs, ours) -> None:
    assert c.agreement(theirs, ours, ["a", "b"])["rank_correlation"] is None


def test_precision_counts_each_group_in_order() -> None:
    labels = [{"group": "V", "about": True}, {"group": "DOW", "about": False},
              {"group": "V", "about": True}]  # fmt: skip
    assert c.precision(labels) == [
        {"kind": "precision", "group": "V", "about": 2, "read": 2, "interval": [0.34, 1.0]},
        {"kind": "precision", "group": "DOW", "about": 0, "read": 1, "interval": [0.0, 0.79]},
    ]
    assert c.precision([]) == []


def test_gdelt_days_adds_the_bars_of_a_day(tmp_path: Path) -> None:
    path = tmp_path / "RTX@hourly.jsonl"
    bars = [("2023-04-01T05:30:00+00:00", {"mentions": 1.0}), ("2023-04-01T23:45:00+00:00", {
        "mentions": 2.0}), ("2023-04-02T00:00:00+00:00", {"words": 5.0})]  # fmt: skip
    path.write_text("".join(json.dumps({"time": t, "values": v}) + "\n" for t, v in bars))
    assert c.gdelt_days(path) == {"2023-04-01": 3.0, "2023-04-02": 0}


def test_the_committed_precision_comes_from_the_committed_labels() -> None:
    labels = [json.loads(x) for x in c.LABELS.read_text().splitlines()]
    assert all(set(x) == {"group", "cik", "id", "day", "url", "about", "note"} for x in labels)
    lines = [json.loads(x) for x in c.OUT.read_text().splitlines()]
    assert [x for x in lines if x["kind"] == "precision"] == c.precision(labels)
