"""One day of NFT sales from the chain's files (#1711)."""

from datetime import date, datetime, timedelta

import certifi
import numpy as np
import pyarrow as pa
import pyarrow.fs as pafs
import pytest

from open_familyoffice.nft import chain, events
from open_familyoffice.nft.chain import DayMissing, Sale
from tests.nft_chain import (
    ANN,
    APES,
    BOB,
    CAT,
    CATS,
    DAN,
    ETH,
    FILES,
    SEAPORT,
    USDC,
    WYVERN,
    Chain,
    blur_2,
    data,
    listing,
    seaport,
    stamp,
)

DAY = date(2022, 7, 1)
NOON = datetime(2022, 7, 1, 12)
AT = stamp(NOON)


@pytest.fixture
def world(tmp_path):
    return Chain(tmp_path)


def _read(world, day=DAY):
    world.write(day)
    return chain.read(day, FILES, str(world.root))


def _sale(token, seller, buyer, eth, venue="opensea", collection=APES):
    return Sale(AT, venue, collection, float(token), seller, buyer, eth)


def test_a_sale_has_its_wallets_from_the_transfer(world):
    world.log(5, 1, USDC, data(1), NOON)  # a log of no interest
    world.move(5, 2, APES, ANN, BOB, 7, NOON)
    world.log(5, 2, SEAPORT, listing(7, 2 * ETH), NOON)
    world.move(5, 3, APES, CAT, DAN, 7, NOON)  # another transaction moved it too
    assert _read(world) == [_sale(7, ANN, BOB, 2.0)]


def test_an_aggregators_buyer_is_the_last_wallet(world):
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 2, APES, ANN, CAT, 7, NOON)
    world.move(5, 2, APES, CAT, BOB, 7, NOON)
    assert _read(world) == [_sale(7, ANN, BOB, 1.0)]


def test_two_sales_of_a_token_in_one_transaction_stay_two(world):
    world.move(5, 2, APES, ANN, CAT, 7, NOON)
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 2, APES, CAT, BOB, 7, NOON)
    world.log(5, 2, events.BLUR_2, blur_2(7, 2 * ETH), NOON)
    assert _read(world) == [_sale(7, ANN, CAT, 1.0), _sale(7, CAT, BOB, 2.0, "blur")]


def test_two_matched_orders_count_once_at_the_higher_price(world):
    bid = seaport([(1, events.WETH, 0, 2 * ETH)], [(2, APES, 7, 1, BOB)])
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.log(5, 2, SEAPORT, bid, NOON)
    world.move(5, 2, APES, ANN, BOB, 7, NOON)
    assert _read(world) == [_sale(7, ANN, BOB, 2.0)]


def test_a_token_that_is_not_erc_721_or_is_new_gives_no_sale(world):
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 2, APES, ANN, BOB, 7, NOON, coin=True)  # its transfer has data
    world.log(5, 3, SEAPORT, listing(8, ETH), NOON)
    world.move(5, 3, APES, events.NATIVE, BOB, 8, NOON)  # minted
    world.log(5, 4, SEAPORT, listing(9, ETH), NOON)
    world.move(5, 4, APES, ANN, BOB, 10, NOON)  # another token
    world.move(5, 4, CATS, ANN, BOB, 9, NOON)  # another collection
    assert _read(world) == []


def test_a_wyvern_sale_takes_the_tokens_moved_before_it(world):
    world.move(5, 2, APES, ANN, BOB, 7, NOON)
    world.log(5, 2, WYVERN, data(1, 2, ETH), NOON)
    world.move(5, 2, CATS, CAT, DAN, 8, NOON)
    world.move(5, 2, CATS, CAT, DAN, 9, NOON)
    world.log(5, 2, WYVERN, data(1, 2, 4 * ETH), NOON)
    world.move(5, 2, APES, ANN, BOB, 10, NOON)  # after the last sale
    assert _read(world) == [_sale(7, ANN, BOB, 1.0), _sale(8, CAT, DAN, 2.0, collection=CATS),
                            _sale(9, CAT, DAN, 2.0, collection=CATS)]  # fmt: skip


@pytest.mark.parametrize(
    ("coin", "share", "sold"),
    [
        (events.WETH, 1.0, 1),
        (USDC, 1.0, 0),
        (USDC, 0.8, 0),  # the price less the fees
        (USDC, 1 + 1e-15, 0),  # the source's rounding
        (USDC, 0.79, 1),  # another transfer, such as a reward
        (USDC, 1.01, 1),
    ],
)
def test_a_wyvern_sale_in_another_coin_does_not_count(coin, share, sold):
    price = 24_999 * ETH
    moves = [chain.Move(1, coin, BOB, ANN, price * share, False),
             chain.Move(2, APES, ANN, BOB, 7.0, True)]  # fmt: skip
    assert len(chain.wyvern(price, moves)) == sold


def test_a_payment_at_either_end_of_its_range_counts():
    for share in chain.PAYMENT:
        paid = chain.Move(1, USDC, BOB, ANN, ETH * share, False)
        assert chain.wyvern(ETH, [paid, chain.Move(2, APES, ANN, BOB, 7.0, True)]) == []


def test_a_free_wyvern_sale_does_not_count():
    token = chain.Move(2, APES, ANN, BOB, 7.0, True)
    assert chain.wyvern(0, [token]) == []
    assert chain.wyvern(1, [token]) == [events.Offer(APES, 7, 1)]


def test_a_wyvern_sale_can_start_a_block():
    event = chain.Event(1, AT, WYVERN, data(1, 2, ETH))
    token = chain.Move(0, APES, ANN, BOB, 7.0, True)
    assert chain.sales([event], [token]) == [_sale(7, ANN, BOB, 1.0)]


def test_two_sales_keep_their_order_when_the_second_is_cheaper(world):
    for sender, receiver, eth in ((ANN, CAT, 2), (CAT, BOB, 1)):
        world.move(5, 2, APES, sender, receiver, 7, NOON)
        world.log(5, 2, SEAPORT, listing(7, eth * ETH), NOON)
    assert _read(world) == [_sale(7, ANN, CAT, 2.0), _sale(7, CAT, BOB, 1.0)]


def test_a_sale_with_no_transfer_gives_none(world):
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 3, APES, ANN, BOB, 7, NOON)
    assert _read(world) == []


def test_a_transfer_with_no_value_is_of_token_zero(world):
    world.log(5, 2, SEAPORT, listing(0, ETH), NOON)
    world.move(5, 2, APES, ANN, BOB, 0, NOON)
    world.moves[0]["value"] = None
    world.move(5, 2, CATS, ANN, BOB, 1, NOON)  # so the column has a type
    assert _read(world) == [_sale(0, ANN, BOB, 1.0)]


def test_a_place_on_the_chain_is_a_whole_number():
    small = pa.table({"block_number": pa.array([25_000_000], pa.int32()),
                      "log_index": pa.array([3], pa.int32())})  # fmt: skip
    found = chain.key(small, "log_index")
    assert found.dtype == np.int64 and found.tolist() == [25_000_000 * chain.SHIFT + 3]


def test_only_the_columns_that_a_sale_needs_are_read(world, monkeypatch):
    asked, real = [], chain.groups

    def spy(files, columns):
        for table, more in real(files, columns):
            asked.append((columns, table.column_names))
            yield table, more

    monkeypatch.setattr(chain, "groups", spy)
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 2, APES, ANN, BOB, 7, NOON)
    _read(world)
    names = [chain.LOG_COLUMNS, chain.LOG_COLUMNS, chain.MOVE_COLUMNS]
    assert [a for a, _ in asked] == names
    assert [sorted(got) for _, got in asked] == [sorted(n) for n in names]


def test_the_days_sales_are_in_the_chains_order(world):
    for block, tx, token in ((9, 1, 3), (5, 4, 2), (5, 2, 1)):
        world.log(block, tx, SEAPORT, listing(token, ETH), NOON)
        world.move(block, tx, APES, ANN, BOB, token, NOON)
    assert [s.token for s in _read(world)] == [1.0, 2.0, 3.0]


def test_a_day_is_missing_until_its_files_are_whole(world):
    with pytest.raises(DayMissing, match="no logs for 2022-07-01"):
        chain.read(DAY, FILES, str(world.root))
    world.write(DAY, whole=False)
    with pytest.raises(DayMissing, match="the logs for 2022-07-01 are not complete"):
        chain.read(DAY, FILES, str(world.root))


def test_a_whole_day_reaches_both_its_ends():
    start, end = datetime(2022, 7, 1), datetime(2022, 7, 2)
    late, edge = timedelta(seconds=1), chain.EDGE
    assert chain.whole(start + edge, end - edge, DAY)
    assert not chain.whole(start + edge + late, end - edge, DAY)
    assert not chain.whole(start + edge, end - edge - late, DAY)


def test_logs_with_no_row_are_not_a_whole_day():
    with pytest.raises(DayMissing, match="not complete"):
        chain.read_logs([], DAY)


def test_other_contracts_can_be_read(world):
    world.log(5, 2, CATS, data(1), NOON)
    world.write(DAY)
    files = chain.parts(FILES, str(world.root), chain.LOGS, DAY)
    found, _ = chain.read_logs(files, DAY, [CATS])
    assert [[e.contract for e in tx] for tx in found.values()] == [[CATS]]


def test_the_public_bucket_needs_no_key(monkeypatch):
    asked = []
    monkeypatch.setattr(pafs, "S3FileSystem", lambda **options: asked.append(options) or FILES)
    assert chain.bucket() is FILES
    assert asked == [
        {"anonymous": True, "region": "us-east-2", "tls_ca_file_path": certifi.where()}
    ]


def test_the_public_bucket_is_the_default(monkeypatch, world):
    monkeypatch.setattr(chain, "bucket", lambda: pafs.SubTreeFileSystem(str(world.root), FILES))
    world.log(5, 2, SEAPORT, listing(7, ETH), NOON)
    world.move(5, 2, APES, ANN, BOB, 7, NOON)
    world.write(DAY)
    (world.root / chain.BUCKET).parent.mkdir(parents=True)
    (world.root / chain.BUCKET).symlink_to(world.root)
    assert chain.read(DAY) == [_sale(7, ANN, BOB, 1.0)]


CANCELLED = "0xf4092a7c54e135dc5f273d6675327b7b7838392537d2f7b63f7acbec8c7cd296"


@pytest.mark.parametrize("topics", [(CANCELLED, "0x" + "0" * 64), (), None])
def test_a_cancelled_order_on_blur_is_not_a_sale(world, topics):
    # Anyone can cancel an order with numbers that read as a sale of their own token (#4800).
    for token, names in ((7, topics), (8, (events.PACKED_SALE,))):
        world.log(5, token, events.BLUR_2, blur_2(token, 5 * ETH), NOON, names)
        world.move(5, token, APES, ANN, BOB, token, NOON)
    assert _read(world) == [_sale(8, ANN, BOB, 5.0, "blur")]


def test_the_topics_are_read_only_when_the_data_can_not_tell():
    def topics(_):
        raise AssertionError("it read the topics")

    clear = [{"address": SEAPORT, "data": data(1, 2, 3)},
             {"address": events.BLUR_2, "data": blur_2(7, ETH, APES, 1)}]  # fmt: skip
    assert chain.filled(clear, pa.array([True, False, True]), topics) == [True, True]
    packed = {"address": events.BLUR_2, "data": blur_2(7, ETH)}
    mine = pa.array([True, False, True, True])
    column = {"topics": pa.chunked_array([[None, [events.PACKED_SALE], [], [CANCELLED]]])}
    assert chain.filled([*clear, packed], mine, column.get) == [True, True, False]
    column = {"topics": pa.chunked_array([[[events.PACKED_SALE, CANCELLED]]])}
    assert chain.filled([packed], pa.array([True]), column.get) == [True]  # the first one counts


def test_one_more_column_is_read_alone():
    class File:
        num_row_groups = 2

        def read_row_group(self, number, columns):
            return {"asked": (number, tuple(columns)), "topics": (number, tuple(columns))}

    found = list(chain.groups([File()], ["asked"]))
    assert [table["asked"] for table, _ in found] == [(0, ("asked",)), (1, ("asked",))]
    assert [more("topics") for _, more in found] == [(0, ("topics",)), (1, ("topics",))]
