"""FRED's FX spot rates and the OECD's short rates, for a currency carry strategy (#656)."""

# Reads data: units

from open_familyoffice import units

SPOT = ("DEXUSEU", "DEXJPUS", "DEXUSUK", "DEXSZUS", "DEXCAUS", "DEXUSAL", "DEXUSNZ", "DEXSDUS",
        "DEXNOUS", "DEXDNUS")  # fmt: skip
COUNTRIES = ("EZ", "JP", "GB", "CH", "CA", "AU", "NZ", "SE", "NO", "DK", "US")


def test_each_g10_spot_rate_and_short_rate_is_a_fred_series_that_cant_be_traded():
    tickers = units.load().tickers
    rates = [f"IR3TIB01{c}M156N" for c in COUNTRIES]
    for ticker, market in [(s, "fx") for s in SPOT] + [(r, "bonds") for r in rates]:
        unit = tickers[ticker]
        assert unit.market == market and unit.tradable is False, ticker
        assert [(s.dataset, s.symbol) for s in unit.sources] == [("fred", ticker)]


def test_a_spot_rate_s_currency_is_the_one_it_is_quoted_in():
    tickers = units.load().tickers
    assert tickers["DEXUSEU"].currency == "USD" and tickers["DEXJPUS"].currency == "JPY"
    assert "US dollars to one euro" in tickers["DEXUSEU"].name
