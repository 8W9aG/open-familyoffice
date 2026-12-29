"""No ticker of the registry has the name of a page of the site's ticker list (#4865)."""

# Reads data: units

from open_familyoffice import units
from open_familyoffice.site import ticker_index as ti


def test_no_registered_ticker_has_the_name_of_a_market_page():
    names = {ti.INDEX} | {slug for slug, _, _ in ti.MARKET_PAGES.values()}
    tickers = {path.stem.lower() for path in (units.REGISTRY / "tickers").glob("*.yaml")}
    assert "art" in tickers and names.isdisjoint(tickers)
