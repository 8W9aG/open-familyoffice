"""No strategy reads a bar's ``Volume``, or it is listed with how it handles the delay (#3290).

Yahoo gives a continuous future's newest bars a wrong Volume at first. The bar's own Volume
comes only once two later weekday bars exist (``docs/soundness.md``, *Execution timing*). A rule
that reads the newest Volume would act on another session's. So the first rule that reads a
Volume fails here until it is listed below.
"""

# Reads data: open_familyoffice/strategies, registry/strategies

import re
from pathlib import Path

ROOT = Path(__file__).parents[1]
CODE = ROOT / "open_familyoffice" / "strategies"
SPECS = ROOT / "registry" / "strategies"
# A strategy's file name, and why the delay of a future's Volume does it no harm.
HANDLED: dict[str, str] = {
    "polymarket_btc_daily_volume_surge_favourites.py": (
        "It reads Coinbase's spot bars, not a future's. The pull leaves out the bar still open."
    ),
}
READS = re.compile(r"""["']Volume["']|\bfield:\s*Volume\b""")  # in code, or a spec's series


def _readers(*folders: Path) -> list[str]:
    return sorted(p.name for folder in folders for p in folder.rglob("*")
                  if p.suffix in {".py", ".yaml"}
                  and READS.search(p.read_text(encoding="utf-8")))  # fmt: skip


def test_no_strategy_reads_a_volume_without_a_reason():
    unlisted = [name for name in _readers(CODE, SPECS) if name not in HANDLED]
    assert not unlisted, f"a future's newest Volume is wrong at first (#3290): {unlisted}"


def test_the_guard_finds_a_reader_in_code_and_in_a_spec(tmp_path):
    (tmp_path / "deep").mkdir()
    (tmp_path / "deep" / "rule.py").write_text('v = bar.values["Volume"]\n')
    (tmp_path / "spec.yaml").write_text("series: {dataset: yahoo-finance, field: Volume}\n")
    (tmp_path / "quoted.yaml").write_text('series: {field: "Volume"}\n')
    (tmp_path / "prose.py").write_text('"""Volume on the Modal Volume."""\nv = b["Close"]\n')
    assert _readers(tmp_path) == ["quoted.yaml", "rule.py", "spec.yaml"]
