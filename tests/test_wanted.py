"""Wanted datasets on strategies and portfolios, ranked on /datasets/wanted/ (#1039)."""

# Reads data: site

from pathlib import Path

import pytest
from labinacan.site import build as site_build

from open_familyoffice import backtests, units
from open_familyoffice.fields import RegistryError
from open_familyoffice.site import site, wanted
from tests.test_units import _write, root  # noqa: F401  (fixture)

HERE = Path("registry/strategies/s.yaml")
TEMPLATES = Path(__file__).parents[1] / "templates"


def _entry(**overrides):
    """A valid wanted dataset mapping with optional field overrides."""
    base = {
        "dataset": "databento-cme-globex",
        "provider": "Databento",
        "access": "paid",
        "cost": "$179/month",
        "adds": "Full CME futures history with expired contracts",
        "expected": "Remove front-month roll bias and test calendar spreads",
        "impact": "high",
    }
    return base | overrides


def test_parse_reads_valid_entries_defaults_and_strips_text():
    assert wanted.parse(HERE, []) == ()
    minimal = {
        "dataset": " norgate-futures ",
        "provider": " Norgate Data ",
        "access": "paid",
        "adds": " Continuous back-adjusted futures ",
        "expected": " Clean roll adjustments ",
    }
    got = wanted.parse(HERE, [_entry(), minimal])
    assert got == (
        wanted.Wanted(
            dataset="databento-cme-globex",
            provider="Databento",
            access="paid",
            adds="Full CME futures history with expired contracts",
            expected="Remove front-month roll bias and test calendar spreads",
            cost="$179/month",
            impact="high",
        ),
        wanted.Wanted(
            dataset="norgate-futures",
            provider="Norgate Data",
            access="paid",
            adds="Continuous back-adjusted futures",
            expected="Clean roll adjustments",
            cost=None,
            impact="medium",
        ),
    )


@pytest.mark.parametrize(
    ("raw", "message"),
    [
        ("not-a-list", "wanted is not a list"),
        (["not-a-mapping"], "not a mapping of fields"),
        ([_entry(extra=1)], "unknown extra"),
        ([{k: v for k, v in _entry().items() if k != "adds"}], "missing adds"),
        ([_entry(dataset="   ")], "wanted dataset must be a non-empty string"),
        ([_entry(provider=123)], "wanted provider must be a non-empty string"),
        ([_entry(adds="")], "wanted adds must be a non-empty string"),
        ([_entry(expected=" ")], "wanted expected must be a non-empty string"),
        ([_entry(cost=" ")], "wanted cost must be a non-empty string"),
        ([_entry(access="subscription")], "access 'subscription' is not one of free, key, paid"),
        ([_entry(impact="huge")], "impact 'huge' is not one of high, medium, low"),
        (
            [_entry(dataset="Norgate"), _entry(dataset="norgate")],
            "wanted lists 'norgate' twice",
        ),
    ],
)
def test_parse_rejects_malformed_entries_and_duplicates(raw, message):
    with pytest.raises(RegistryError, match=message):
        wanted.parse(HERE, raw)


def test_rank_groups_case_insensitively_fills_cost_and_sorts_deterministically(root):  # noqa: F811
    # Empty wanted lists rank to nothing.
    reg_empty = units.load(root)
    assert wanted.rank(reg_empty) == ()
    before_fp = backtests.fingerprint(reg_empty.strategies["hold-a"])

    # Add two more strategies so we can verify every sort key: score, count, high, name.
    _write(
        root,
        "strategies",
        "hold-a",
        (root / "strategies" / "hold-a.yaml").read_text()
        + "wanted:\n"
        + "  - dataset: Norgate\n    provider: Norgate Data\n    access: paid\n"
        + "    adds: Delisted stocks\n    expected: Lower survivorship bias\n    impact: medium\n"
        + "  - dataset: AlphaData\n    provider: Alpha\n    access: key\n"
        + "    adds: Tick quotes\n    expected: Better spreads\n    impact: high\n"
        + "  - dataset: BetaData\n    provider: Beta\n    access: free\n"
        + "    adds: Daily volume\n    expected: Better volume caps\n    impact: medium\n",
    )
    _write(
        root,
        "strategies",
        "pair",
        (root / "strategies" / "pair.yaml").read_text()
        + "wanted:\n"
        + "  - dataset: norgate\n    provider: Norgate Data\n    access: paid\n"
        + "    cost: '$500/year'\n"
        + "    adds: Delisted equities\n    expected: Realistic short leg\n    impact: medium\n"
        + "  - dataset: AlphaData\n    provider: Alpha\n    access: key\n"
        + "    adds: Quotes\n    expected: Tighter fill check\n    impact: low\n"
        + "  - dataset: BetaData\n    provider: Beta\n    access: free\n"
        + "    adds: Volume\n    expected: Cap checks\n    impact: medium\n",
    )
    _write(
        root,
        "portfolios",
        "mix",
        (root / "portfolios" / "mix.yaml").read_text()
        + "wanted:\n"
        + "  - dataset: norgate\n    provider: Norgate Data\n    access: paid\n"
        + "    cost: '$600/year'\n"
        + "    adds: Full index history\n    expected: Honest pool backtest\n    impact: medium\n"
        + "  - dataset: prices\n    provider: Example\n    access: free\n"
        + "    adds: Intraday bars\n    expected: Better timing\n    impact: low\n",
    )

    reg = units.load(root)
    # Adding wanted to a strategy does not alter its backtest fingerprint.
    assert backtests.fingerprint(reg.strategies["hold-a"]) == before_fp

    ranked = wanted.rank(reg)
    # Scores: Norgate=6 (3 units), AlphaData=4 (2 units, 1 high), BetaData=4 (2 units, 0 high).
    # prices scores 1 from 1 unit.
    assert [r.dataset for r in ranked] == ["Norgate", "AlphaData", "BetaData", "prices"]
    assert [(r.score, r.count, r.high) for r in ranked] == [
        (6, 3, 0),
        (4, 2, 1),
        (4, 2, 0),
        (1, 1, 0),
    ]
    # Cost backfilled from the first unit that supplied one ("$500/year"), not overwritten by later.
    assert ranked[0].cost == "$500/year"
    assert ranked[0].provider == "Norgate Data" and ranked[0].access == "paid"
    # Requests for AlphaData are ordered by impact descending (high before low).
    assert [(req.kind, req.unit, req.impact) for req in ranked[1].requests] == [
        ("strategies", "hold-a", "high"),
        ("strategies", "pair", "low"),
    ]


def test_site_builds_datasets_wanted_page_and_links_from_units(root, tmp_path):  # noqa: F811
    # First build with no wanted datasets shows the empty state and omits unit sections.
    out_empty = tmp_path / "dist-empty"
    site_build.build(out_empty, templates=TEMPLATES, sections=(site.units_section(root),))
    empty_page = (out_empty / "datasets" / "wanted" / "index.html").read_text()
    assert "No wanted datasets listed yet." in empty_page
    assert "Wanted datasets" not in (out_empty / "strategies" / "hold-a.html").read_text()
    assert "Wanted datasets" not in (out_empty / "portfolios" / "mix.html").read_text()
    assert (
        'href="../datasets/wanted/index.html"'
        in (out_empty / "datasets" / "index.html").read_text()
    )

    # Now add wanted entries (both unregistered and registered) and verify the ranked page.
    _write(
        root,
        "strategies",
        "hold-a",
        (root / "strategies" / "hold-a.yaml").read_text()
        + "wanted:\n"
        + "  - dataset: orats\n    provider: ORATS\n    access: paid\n    cost: '$99/month'\n"
        + "    adds: Option chains\n    expected: Price option strategies\n    impact: high\n",
    )
    _write(
        root,
        "portfolios",
        "mix",
        (root / "portfolios" / "mix.yaml").read_text()
        + "wanted:\n"
        + "  - dataset: prices\n    provider: Example\n    access: free\n"
        + "    adds: Intraday bars\n    expected: Better execution\n    impact: low\n",
    )
    out = tmp_path / "dist"
    site_build.build(out, templates=TEMPLATES, sections=(site.units_section(root),))
    page = (out / "datasets" / "wanted" / "index.html").read_text()
    assert "<h1" in page and "Wanted datasets" in page
    # orats (score 3) appears before prices (score 1).
    assert page.index("orats") < page.index("prices")
    assert "$99/month" in page
    # Registered dataset links to its page; requesting units link back to theirs.
    assert 'href="../../datasets/prices.html"' in page
    assert 'href="../../strategies/hold-a.html"' in page
    assert 'href="../../portfolios/mix.html"' in page
    # Unit pages display their wanted datasets and link to /datasets/wanted/.
    strat_page = (out / "strategies" / "hold-a.html").read_text()
    port_page = (out / "portfolios" / "mix.html").read_text()
    assert "Wanted datasets" in strat_page and "orats" in strat_page
    assert 'href="../datasets/wanted/index.html"' in strat_page
    assert "Wanted datasets" in port_page and "prices" in port_page
    assert 'href="../datasets/wanted/index.html"' in port_page
