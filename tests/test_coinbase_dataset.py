"""Coinbase Exchange as the crypto dataset that keeps dead coins (#663)."""

# Reads data: units

from open_familyoffice import units


def test_coinbase_keeps_its_delisted_coins_and_is_free():
    dataset = units.load().datasets["coinbase-exchange"]
    assert (dataset.access, dataset.survivorship, dataset.publish) == ("free", "free", "derived")
    assert "delisted" in dataset.description and "coinbase.py" in dataset.description  # #935
