"""The sales in the events of OpenSea's and Blur's contracts on Ethereum (#1711).

A marketplace's contract writes one event for each order that it fills. An event's data is a row
of 32-byte words in hexadecimal. :func:`offers` turns one event into the tokens that it sold and
their price. It reads only the data, not the event's topics, which are the largest column of the
source. So it tells the events of one contract apart by their number of words. Blur's second
exchange has two events of three words: a sale and a cancelled order. So :mod:`chain` reads the
signature of those (:func:`unclear`, #4800).

The contracts:

- OpenSea's Wyvern, versions 1 and 2, to August 2022. Its event gives only a price, so the tokens
  come from the transfers beside it.
- OpenSea's Seaport, versions 1.1 to 1.6, from June 2022.
- Blur's first exchange, from October 2022, and its second, from July 2023.

Only a price in ETH, wrapped ETH or Blur's own ETH pool counts.
"""

from __future__ import annotations

from typing import NamedTuple

OPENSEA, BLUR = "opensea", "blur"
WYVERN = frozenset({"0x7be8076f4ea4a4ad08075c2508e481d6c946d12b",
                    "0x7f268357a8c2552623316e2562d90e642bb538e5"})  # fmt: skip
SEAPORT = frozenset({"0x00000000006c3852cbef3e08e8df289169ede581",  # 1.1
                     "0x00000000000006c7676171937c444f6bde3d6282",  # 1.2
                     "0x0000000000000ad24e80fd803c6ac37206a45f15",  # 1.3
                     "0x00000000000001ad428e4906ae43d8f9852d0dd6",  # 1.4
                     "0x00000000000000adc04c56bf30ac9d3c0aaf14dc",  # 1.5
                     "0x0000000000000068f116a894984e2db1123eb395"})  # 1.6  # fmt: skip
BLUR_1 = "0x000000000000ad05ccc4f10045630fb830b95127"
BLUR_2 = "0xb2ecfe4e4d61f8790bbb9de2d1259b9e2410cea5"
VENUES = {**dict.fromkeys(WYVERN | SEAPORT, OPENSEA), BLUR_1: BLUR, BLUR_2: BLUR}
WETH = "0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2"
BLUR_POOL = "0x0000000000a39bb272e79075ade125fd351887ac"
NATIVE = "0x" + "0" * 40  # the address that stands for ETH itself
ETHER = frozenset({NATIVE, WETH, BLUR_POOL})  # the payments that count, each worth one ETH
WEI = 10**18  # the units in one ETH
WORD = 64  # the hexadecimal digits in one word
ERC721 = 2  # Seaport's number for a token of an ERC-721 contract
COINS = (0, 1)  # Seaport's numbers for ETH and for an ERC-20 token
SPENT, RECEIVED = 4, 5  # the words of one item in a Seaport order's offer and consideration
ORDER_AT = 4  # the word where a Seaport order's offer starts, and the count of its words before
WYVERN_WORDS = 3  # the words of a Wyvern sale
PACKED = (3, 4)  # the words of a Blur 2 sale of one token, without a fee and with one
UNCLEAR = 3  # the words of a Blur 2 sale without a fee, and of a cancelled order
# The signature of that sale, Execution721Packed(bytes32,uint256,uint256): an event's first topic.
PACKED_SALE = "0x1d5e12b51dee5e4d34434576c3fb99714a85f57b0fd546ada4b0bddd736d12b2"
EXECUTION = 15  # the words of a Blur 2 sale with every field on its own
ADDRESS = 40  # the hexadecimal digits of an address


class Offer(NamedTuple):
    """One token sold by one event: its contract, its number, and the price in wei."""

    collection: str
    token: int
    wei: int


def words(data: str) -> list[str]:
    """An event's data as words.

    Args:
        data: The data, with its ``0x``.

    Returns:
        The whole words. A part of a word at the end is left out.

    Examples:
        >>> len(words("0x" + "0" * 128))
        2
        >>> words("0x")
        []
    """
    body = data[2:]
    return [body[i : i + WORD] for i in range(0, len(body) - WORD + 1, WORD)]


def number(word: str) -> int:
    """The number that some hexadecimal digits write.

    Args:
        word: The digits, such as a word.

    Returns:
        The number.

    Examples:
        >>> number("0" * 62 + "1f")
        31
    """
    return int(word, 16)


def address(word: str) -> str:
    """The address in the last 20 bytes of a word.

    Args:
        word: The word.

    Returns:
        The address, with its ``0x``.
    """
    return "0x" + word[-ADDRESS:]


def split(collections: list[tuple[str, int]], wei: int) -> list[Offer]:
    """Share an order's price equally among its tokens.

    Args:
        collections: Each token's contract and number.
        wei: The order's price.

    Returns:
        One sale for each token. None when the tokens are of two contracts, because their
        shares of the price aren't known.
    """
    if len({c for c, _ in collections}) != 1:
        return []
    return [Offer(c, token, wei // len(collections)) for c, token in collections]


def items(row: list[str], at: int, size: int) -> list[list[str]]:
    """The items of one list in a Seaport order.

    Args:
        row: The event's words.
        at: The word that holds the list's length.
        size: The words of one item.

    Returns:
        Each item's words.
    """
    first = at + 1
    end = min(first + number(row[at]) * size, len(row))  # a broken length can't run past the data
    return [row[i : i + size] for i in range(first, end, size)]


def tokens(found: list[list[str]]) -> list[tuple[str, int]]:
    """The ERC-721 tokens among a Seaport order's items.

    Args:
        found: The items.

    Returns:
        Each token's contract and number.
    """
    return [(address(i[1]), number(i[2])) for i in found if number(i[0]) == ERC721]


def paid(found: list[list[str]]) -> int:
    """The wei that a Seaport order's items pay.

    Args:
        found: The items of one side.

    Returns:
        The sum, or 0 when an item is another coin than ETH.
    """
    coins = [i for i in found if number(i[0]) in COINS]
    if any(address(i[1]) not in ETHER for i in coins):
        return 0
    return sum(number(i[3]) for i in coins)


def seaport(row: list[str]) -> list[Offer]:
    """The sales in one of Seaport's events.

    A listing offers tokens and asks for ETH. A bid offers wrapped ETH and asks for tokens. An
    order that has tokens on both sides is a swap, and has no price.

    Args:
        row: The event's words.

    Returns:
        The sales. None for an event that isn't a filled order.
    """
    if len(row) <= ORDER_AT or number(row[2]) != ORDER_AT * 32:
        return []
    offered = items(row, ORDER_AT, SPENT)
    asked = items(row, number(row[3]) // 32, RECEIVED)
    gives, takes = tokens(offered), tokens(asked)
    if bool(gives) == bool(takes):
        return []
    return split(gives, paid(asked)) if gives else split(takes, paid(offered))


def blur_1(row: list[str]) -> list[Offer]:
    """The sale in an event of Blur's first exchange.

    Args:
        row: The event's words: where the sell order starts, its hash, and the same for the buy.

    Returns:
        The sale. None for an event that isn't a match, or for a price in another coin.
    """
    if len(row) <= EXECUTION:
        return []
    at = number(row[0]) // 32
    collection, token, _, coin, price = row[at + 3 : at + 8]
    if address(coin) not in ETHER:
        return []
    return [Offer(address(collection), number(token), number(price))]


def blur_2(row: list[str]) -> list[Offer]:
    """The sale in an event of Blur's second exchange.

    Most sales are packed. One word has the token in its first 11 bytes, and the maker's address in
    its last 20. The next has the order's side, 11 bytes of price, and the collection.

    Args:
        row: The event's words.

    Returns:
        The sale. None for an event that isn't a sale of an ERC-721 token.
    """
    if len(row) in PACKED:
        token, price = row[1][:22], row[2][2:24]
        return [Offer(address(row[2]), number(token), number(price))]
    if len(row) == EXECUTION and number(row[4]) == 0:
        return [Offer(address(row[3]), number(row[1]), number(row[7]))]
    return []


def unclear(contract: str, data: str) -> bool:
    """Whether an event's data can't tell a sale from a cancelled order.

    Args:
        contract: The contract that wrote the event.
        data: The event's data.

    Returns:
        Whether only the event's signature, :data:`PACKED_SALE` or another, can tell.
    """
    return contract == BLUR_2 and len(words(data)) == UNCLEAR


def offers(contract: str, data: str) -> list[Offer]:
    """The sales that one event gives by itself.

    Args:
        contract: The contract that wrote the event.
        data: The event's data.

    Returns:
        The sales with a price. Wyvern's events name no token, so they give none here.
    """
    row = words(data)
    if contract in SEAPORT:
        found = seaport(row)
    elif contract == BLUR_1:
        found = blur_1(row)
    elif contract == BLUR_2:
        found = blur_2(row)
    else:
        found = []
    return [o for o in found if o.wei > 0]


def wyvern_price(contract: str, data: str) -> int | None:
    """The price in a sale of OpenSea's Wyvern exchange.

    Args:
        contract: The contract that wrote the event.
        data: The event's data.

    Returns:
        The price in the coin's own units, or None for another event.
    """
    if contract not in WYVERN or len(row := words(data)) != WYVERN_WORDS:
        return None
    return number(row[2])
