"""What a Masterworks filing says about one painting: its offering, its value and its sale (#1710).

Each painting has its own company, such as Masterworks 013, LLC. From 2022, new paintings are
series of the Masterworks Vault companies, and in June 2026 most older companies became series
too. The painting keeps its number: Masterworks 075, LLC became Series 075.

The filings follow a fixed wording, so these functions read them with patterns. A pattern that
doesn't match gives no field. It never gives a guess.
"""

from __future__ import annotations

import re

# The fields of a bar. Each amount is in US dollars.
PRICE = "offer_price"  # the offering price of a Class A share
RAISED = "raised"  # the most that the offering can raise
COST = "artwork_cost"  # what the company pays for the painting, from the amount raised
NAV = "nav"  # the company's own estimate of a share's net asset value
SOLD = "sale_price"  # the price of the painting at its sale
PAID = "distribution"  # what each share receives after the sale
RETURN = "net_return"  # the yearly return that the company reports for the sale, as a fraction
ROLLED = "rolled_up"  # 1 when the company says that the painting moves into a Vault series

MONEY = r"\$ ?(\d[\d,]*(?:\.\d+)?)"
PRICED = re.compile(MONEY + r" per Class A (?:ordinary )?share", re.I)
MAXIMUM = re.compile(MONEY + r" Maximu ?m Offering Amount", re.I)
BOUGHT = (
    re.compile(r"purchase price of (?:approximately )?" + MONEY, re.I),
    re.compile(r"\b(?:acquired?|purchased?) the (?:Painting|Artwork)[^$]{0,300}?" + MONEY, re.I),
    re.compile(r"\bpurchase the Painting.{0,300}?,? or (?:US)?" + MONEY, re.I),  # after a HK$ price
    re.compile(MONEY + r" of the proceeds of this Offering will be used [^$]{0,60}?acquisition"),
)
# A painting costs about 90% of what its offering raises. Another amount outside these shares
# of it is something else, such as an auction record.
SHARE = (0.7, 1.0)
# A Vault's circular has one table of uses for each series. Some tables have a second dollar sign,
# or a space in an amount, such as "$ $ 286 ,000".
USED = r"\$[ $]*(\d[\d,]*(?:\.\d+)?(?: ,\d{3})*)"
USES = re.compile(r"Series (\d{1,6}) Uses Amount [^$]{0,80}?Acquisition of (?:the )?Artwork "
                  r"(?:\(\d\) )?" + USED + r"[^$]{0,80}?" + USED + r"[^$]{0,40}?Total Proceeds "
                  + USED)  # fmt: skip
VALUED = re.compile(r"Estimated NAV Per Share[^$]{0,160}? (?:was|is) " + MONEY)
LISTED = re.compile(r"\bSeries (\d{1,6}) " + MONEY)
DISTRIBUTED = re.compile(r"distribution in the amount of (?:approximately )?" + MONEY, re.I)
ANNUAL = re.compile(r"net annualized return of (?:approximately )?(-?\d+(?:\.\d+)?) ?%", re.I)
SALE = re.compile(r"\b(?:sell|sold|purchase)\b[^$]{0,600}?for " + MONEY)
BODY = re.compile(r"\bItem \d+\.")  # the first heading after a report's cover
SERIES = re.compile(r"\bSeries (\d{1,6})\b")
ROLL = re.compile(r"[“\"]roll up[”\"]", re.I)
HEAD = 6_000  # the characters of a circular that hold its cover


def number(words: str) -> float:
    """An amount as a filing writes it.

    Args:
        words: The digits, with commas between thousands. A space in them counts for nothing.

    Returns:
        The amount.

    Examples:
        >>> number("1,518,000")
        1518000.0
    """
    return float(words.replace(",", "").replace(" ", ""))


def _first(pattern: re.Pattern[str], words: str) -> float | None:
    """The first amount that a pattern finds.

    Args:
        pattern: The pattern, whose first group is the amount.
        words: The text.

    Returns:
        The amount, or None when the pattern isn't there.
    """
    found = pattern.search(words)
    return number(found.group(1)) if found else None


def circular(words: str) -> dict[str, float]:
    """The terms on the offering circular of a company that holds one painting.

    Args:
        words: The circular's text (``spinoff_terms.text``).

    Returns:
        The price, the amount raised and the painting's cost, or nothing for a supplement,
        which states no terms.
    """
    cover = words[:HEAD]
    price, raised = _first(PRICED, cover), _first(MAXIMUM, cover)
    if price is None or raised is None:
        return {}
    low, high = (share * raised for share in SHARE)
    costs = (number(m.group(1)) for pattern in BOUGHT for m in pattern.finditer(words))
    cost = next((c for c in costs if low <= c <= high), None)
    return {PRICE: price, RAISED: raised} | ({} if cost is None else {COST: cost})


def series_terms(words: str) -> dict[int, dict[str, float]]:
    """The terms of each series that a Vault's circular offers.

    What an offering raises is the painting's cost and the expense together. So where the table's
    cost and total don't fit, the expense shows which of the two has a typo (#1710).

    Args:
        words: The circular's text.

    Returns:
        The price, the amount raised and the painting's cost, by the series' number. A series
        with an amount of zero is left out, because its table states no offering.
    """
    price = _first(PRICED, words)
    if price is None:
        return {}
    found = {}
    for m in USES.finditer(words):
        cost, expense, raised = (number(m.group(n)) for n in (2, 3, 4))
        if cost <= 0 or raised <= 0:  # one bad table must not hide the other series
            continue
        if not SHARE[0] <= cost / raised <= SHARE[1]:  # a typo in one amount: the sum tells which
            total = cost + expense
            if SHARE[0] <= cost / total:
                raised = total
            else:
                cost = raised - expense
        found[int(m.group(1))] = {PRICE: price, RAISED: raised, COST: cost}
    return found


def listed(words: str) -> dict[int, float]:
    """The value of a share of each series, from a Vault's quarterly report.

    Args:
        words: The report's text.

    Returns:
        The values by the series' number, or nothing for another report.
    """
    if "Series Estimated NAV Per Share" not in words:
        return {}
    return {int(m.group(1)): number(m.group(2)) for m in LISTED.finditer(words)}


def subject(words: str) -> int | None:
    """The series that a Vault's report is about: the first one named after the cover.

    The cover lists every series of the Vault, so a series named there says nothing (#1710).

    Args:
        words: The report's text.

    Returns:
        The series' number, or None when the report is about the whole Vault.
    """
    body = BODY.search(words)
    named = SERIES.search(words, body.start()) if body else None
    return int(named.group(1)) if named else None


def report(words: str, series: int | None = None) -> dict[str, float]:
    """What a current report (Form 1-U) says about one painting.

    Args:
        words: The report's text.
        series: The painting's series number in a Vault, or None for a company of its own.

    Returns:
        The fields that the report states, or nothing when it is about something else.
    """
    if series is not None and (values := listed(words)):
        return {NAV: values[series]} if series in values else {}
    if series is not None and subject(words) != series:
        return {}
    paid = _first(DISTRIBUTED, words)
    if paid is not None:
        found, yearly, price = {PAID: paid}, ANNUAL.search(words), _first(SALE, words)
        if price is not None:
            found[SOLD] = price
        if yearly is not None:
            found[RETURN] = round(float(yearly.group(1)) / 100, 6)
        return found
    if ROLL.search(words):
        return {ROLLED: 1.0}
    stated = VALUED.findall(words)
    return {NAV: number(stated[-1])} if stated else {}
