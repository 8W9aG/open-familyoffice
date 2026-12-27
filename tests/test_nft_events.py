"""The sales in the marketplaces' events (#1711)."""

import pytest

from open_familyoffice.nft import events
from open_familyoffice.nft.events import Offer
from tests.nft_chain import (
    ANN,
    APES,
    BOB,
    CATS,
    DAN,
    ETH,
    SEAPORT,
    USDC,
    WYVERN,
    blur_2,
    data,
    listing,
    seaport,
)

PAY = (0, events.NATIVE, 0)


def test_words_leave_out_a_part_of_a_word():
    assert events.words("0x" + "a" * 64 + "b" * 64 + "c" * 63) == ["a" * 64, "b" * 64]


def test_a_listing_sells_a_token_at_its_price_with_the_fees():
    assert events.offers(SEAPORT, listing(5, 2 * ETH, fee=ETH // 10)) == [Offer(APES, 5, 2 * ETH)]


def test_a_bid_buys_a_token_with_what_it_offers():
    bid = seaport([(1, events.WETH, 0, 3 * ETH)],
                  [(2, CATS, 9, 1, BOB), (1, events.WETH, 0, ETH // 10, DAN)])  # fmt: skip
    assert events.offers(SEAPORT, bid) == [Offer(CATS, 9, 3 * ETH)]


def test_a_bundle_of_one_collection_shares_its_price():
    two = seaport([(2, APES, 1, 1), (2, APES, 2, 1)], [(*PAY, 3 * ETH, ANN)])
    assert events.offers(SEAPORT, two) == [
        Offer(APES, 1, 3 * ETH // 2),
        Offer(APES, 2, 3 * ETH // 2),
    ]
    mixed = seaport([(2, APES, 1, 1), (2, CATS, 2, 1)], [(*PAY, 3 * ETH, ANN)])
    assert events.offers(SEAPORT, mixed) == []


@pytest.mark.parametrize(
    "body",
    [
        seaport([(2, APES, 1, 1)], [(2, CATS, 1, 1, ANN)]),  # a swap
        seaport([(3, APES, 1, 1)], [(*PAY, ETH, ANN)]),  # an ERC-1155 item
        seaport([(2, APES, 1, 1)], [(1, USDC, 0, ETH, ANN)]),  # another coin
        seaport([(2, APES, 1, 1)], [(*PAY, ETH, ANN), (1, USDC, 0, 5, DAN)]),  # partly
        seaport([(2, APES, 1, 1)], []),  # a gift
        data(7),  # a cancelled order
        data(1, 2, 3, 4),
        data(1, 2, 5 * 32, 4, 5),  # an event with another layout
        data(1, 2, 4 * 32, 4),  # too short to have an offer
        "0x",
    ],
)
def test_what_is_not_a_sale_for_eth_gives_none(body):
    assert events.offers(SEAPORT, body) == []


def _blur_1(coin, price=ETH):
    order = [ANN, 1, 0, APES, 77, 1, coin, price, 0, 0, 0, 0, 0]
    return data(4 * 32, 0, 17 * 32, 0, *order, *order)


def test_the_first_blur_exchange_names_the_token_and_the_coin():
    for coin in events.ETHER:
        assert events.offers(events.BLUR_1, _blur_1(coin)) == [Offer(APES, 77, ETH)]
    assert events.offers(events.BLUR_1, _blur_1(USDC)) == []
    other = data(0, 0, 0, APES, 1, 1, events.NATIVE, ETH, *[0] * 7)  # it has 15 words
    assert events.offers(events.BLUR_1, other) == []


def test_the_second_blur_exchange_packs_most_sales():
    want = [Offer(APES, 1234, 7 * ETH)]
    assert events.offers(events.BLUR_2, blur_2(1234, 7 * ETH)) == want
    assert events.offers(events.BLUR_2, blur_2(1234, 7 * ETH, APES, 9)) == want
    assert events.offers(events.BLUR_2, data(7, 8)) == []


def test_the_second_blur_exchange_has_a_long_event_too():
    def long(kind):
        return data(ANN, 1234, 1, APES, kind, 7, 0, 5 * ETH, *[0] * 7)

    assert events.offers(events.BLUR_2, long(0)) == [Offer(APES, 1234, 5 * ETH)]
    assert events.offers(events.BLUR_2, long(1)) == []  # an ERC-1155 item


def test_a_free_sale_has_no_price():
    assert events.offers(events.BLUR_2, blur_2(1, 0)) == []
    assert events.offers(events.BLUR_2, blur_2(1, 1)) == [Offer(APES, 1, 1)]


def test_a_price_is_exact_and_can_fill_its_bytes():
    large = (1 << 87) + 1
    assert events.offers(events.BLUR_2, blur_2(1, large)) == [Offer(APES, 1, large)]
    assert events.split([(APES, 1)], large) == [Offer(APES, 1, large)]


def test_an_item_has_only_its_own_words():
    row = ["0" * 63 + "2", "a", "b", "c", "d", "e"]
    assert events.items(row, 0, 2) == [["a", "b"], ["c", "d"]]
    assert events.items(["f" * 64, "a", "b"], 0, 2) == [["a", "b"]]  # a broken length


def test_wyvern_gives_a_price_and_no_token():
    assert events.wyvern_price(WYVERN, data(1, 2, 3 * ETH)) == 3 * ETH
    assert events.wyvern_price(WYVERN, data(1, 2, 3, 4)) is None
    assert events.wyvern_price(SEAPORT, data(1, 2, 3)) is None
    assert events.offers(WYVERN, data(1, 2, 3)) == []
    assert events.offers(WYVERN, listing(5, ETH)) == []
