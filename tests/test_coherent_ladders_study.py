"""The checks on Polymarket's replies in the coherent-ladders study (#4209)."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import coherent_ladders_study as study  # noqa: E402

GOOD = "0x" + "0a" * 32


def test_a_condition_id_is_kept_and_anything_else_is_no_file_name():
    assert study.condition(GOOD) == GOOD
    for bad in ("../" + GOOD, GOOD + "/x", GOOD[:-1], GOOD.upper(), "", None, 5):
        with pytest.raises(ValueError, match="^not a condition id: "):
            study.condition(bad)
