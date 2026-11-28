"""The Modal app imports, so that an error in its image shows in the PR, not at deploy (#105)."""

import importlib.util
from pathlib import Path

import modal

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "modal_app.py"


def test_the_modal_app_imports_with_its_tick_and_dependencies():
    spec = importlib.util.spec_from_file_location("modal_app", SCRIPT)
    modal_app = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modal_app)  # no token: Modal looks nothing up until a deploy
    assert modal_app.app.name == "open-familyoffice"
    assert isinstance(modal_app.tick, modal.Function)
    assert isinstance(modal_app.import_optionsdx, modal.Function)  # #240, run by hand
    assert any(d.startswith("yfinance") for d in modal_app.DEPENDENCIES)


def test_the_app_mounts_the_stores_volume():
    """The app writes the Volume's name out, so it must be store.VOLUME (#300)."""
    from open_familyoffice.store import VOLUME

    assert f'modal.Volume.from_name("{VOLUME}", create_if_missing=True)' in SCRIPT.read_text()
