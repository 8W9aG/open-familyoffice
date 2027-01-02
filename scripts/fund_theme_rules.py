"""The frozen rules of the study on thematic fund holdings and later disclosures (#5258).

The plan on #5258 fixed these rules before any label or score existed. This file reads no
network and no store. ``fund_theme_data.py`` reads the SEC's files, and
``fund_theme_study.py`` fits the models.
"""

from __future__ import annotations

import bisect
import re
from collections.abc import Mapping, Sequence

import numpy as np

Matrix = np.ndarray

AI, ENERGY = "ai", "energy"  # the two themes
THEMES = (AI, ENERGY)
DIMENSIONS = 32  # the vectors' length, as in He, Hsu, Tamoni and Zhang (2026)
ROLE_SENTENCES = 2  # the fewest sentences that make a role
STRICT_SENTENCES = 5  # the fewest of the stricter outcome, a sensitivity
SIZE_GROUPS = 5  # the size groups of the permutation test
CUSIP = re.compile(r"[0-9A-Z]{9}")

_AI_FUND = re.compile(
    r"artificial intelligence|\bA\.?I\.?\b|machine learning|\brobot\w*|\bgenerative\b", re.I
)
_ENERGY_FUND = re.compile(
    r"\bsolar\b|\b(?:clean|green|renewables?|wind|hydrogen|alternative)\b"
    r"(?=.*\b(?:energy|power|tech\w*|edge)\b)|\bclean(?:tech|edge)\b",
    re.I,
)
# Funds whose holdings don't show a theme: derivatives, bonds, and funds run by a model.
_NOT_THEME = re.compile(
    r"\b(?:ultra\w*|[23]x|-?1x|bull|bear|short|inverse|leveraged|daily|covered call|"
    r"option\w*|income|yield\w*|premium|buffer\w*|bonds?|treasury|futures)\b|"
    r"\bA\.?I\.?[- ](?:powered|enhanced|managed|driven)|"
    r"(?:powered|enhanced|managed|driven) by (?:A\.?I\b|artificial)",
    re.I,
)
# Funds that a model runs, whose names the pattern above can't tell from AI's own funds.
RUN_BY_AI = re.compile(
    r"^(?:Merlyn\.AI|Draco Evolution AI|Optimize AI Smart Sentiment|AI Quality Growth)", re.I
)
SERIES = re.compile(r"S\d{9}")  # a real series. A closed-end fund has none.
ETF_NAME = re.compile(r"\bETFs?\b|exchange[- ]traded", re.I)
MARKET_FUND = re.compile(r"\btotal (?:U\.?S\.? )?stock market\b", re.I)

_TERMS = {
    AI: r"artificial intelligence|\bAI\b|machine learning|deep learning|neural networks?|"
    r"large language models?",
    ENERGY: r"clean energy|renewable energy|solar|wind (?:energy|power|turbines?|farms?)|"
    r"green hydrogen|fuel cells?|renewable power|renewable fuels?|renewable diesel",
}
TERMS = {
    theme: re.compile(words, re.I if theme == ENERGY else 0) for theme, words in _TERMS.items()
}
_ANY_CASE = re.compile(_TERMS[AI].replace(r"|\bAI\b", ""), re.I)  # "AI" alone needs its capitals
_MAKES = (
    r"design|develop|manufactur|produc|sell|suppl|provid|offer|market|build|construct|install|"
    r"deliver|deploy|own|operat|generat|licens|launch"
)
# The firm is the subject, and its verb says that it makes, sells or supplies. Many firms
# write their own name or initials, as NextEra Energy writes "NEER".
_SUBJECT = (
    r"(?:\b(?i:we|the company|our (?:company|subsidiar\w+|business\w*|segments?))\b|"
    r"\b(?!AI\b|US\b|USA\b|SEC\b|EU\b)[A-Z]{2,6}\b{name})"
)
_DOES = rf"[^.;]{{0,80}}?\b(?i:{_MAKES})\w*\b"
_OWN = re.compile(
    r"\bour\b[^.;]{0,80}?\b(?:products?|platforms?|solutions?|software|services|systems?|chips?|"
    r"processors?|projects?|facilities|plants?|modules?|technolog\w+)\b",
    re.I,
)
# A risk, a plan to use a tool, and a rule of law are no role.
_NOT_ROLE = re.compile(
    r"\b(?:may|might|could|risks?|regulat\w+|compet\w+|legislation|cyber\w*|threats?|"
    r"internal(?:ly)?|our employees)\b",
    re.I,
)
# A heading, and not a reference to it: no quote, comma or joining word stands beside it.
_ALONE = (
    r"(?<![“\"‘'(])(?<!\bsee )(?<!\bin )(?<!\bunder )(?<!\band )(?<!\bto )(?<!\bof )(?<!\bwith )"
    r"(?<!part i, )"
)


def _spaced(word: str) -> str:
    """A pattern for a word that the markup may have split, such as "B USINESS".

    Args:
        word: The word.

    Returns:
        The pattern.
    """
    return r"\s?".join(word)


_ITEM = r"item\s*{n}\s*[.:]?\s*[-–—:|]?\s*"
_LONE_END = r"(?!\s*[,”\"’)]|\s+(?:of|in|and|for|section|above|below)\b)"
_START = re.compile(
    _ALONE
    + _ITEM.format(n="1")
    + r"(?:description\s+of\s+)?(?:our\s+)?"
    + _spaced("business")
    + _LONE_END,
    re.I,
)
_STOP = re.compile(
    _ALONE
    + "(?:"
    + "|".join(
        _ITEM.format(n=n) + words + _LONE_END
        for n, words in (
            ("1a", _spaced("risk") + r"\s+" + _spaced("factors")),
            ("1b", _spaced("unresolved")),
            ("2", r"(?:description\s+of\s+)?(?:our\s+)?" + _spaced("propert")),
        )
    )
    + ")",
    re.I,
)
BUSINESS_WORDS = 400  # the fewest words of an Item 1, so that a contents entry isn't one
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z“\"])")


def theme(name: str) -> str | None:
    """The theme that a fund's name states, if any.

    Args:
        name: The series' name, as the report itself gives it.

    Returns:
        :data:`AI`, :data:`ENERGY` or None. A name with both themes counts as AI.
    """
    if _NOT_THEME.search(name) or RUN_BY_AI.search(name):
        return None
    if _AI_FUND.search(name):
        return AI
    return ENERGY if _ENERGY_FUND.search(name) else None


def cusip(reported: str, isin: str) -> str | None:
    """A holding's CUSIP, from its own field or from inside a US ISIN.

    Args:
        reported: The CUSIP field, which some funds fill with zeros or "N/A".
        isin: The ISIN, or an empty string.

    Returns:
        The nine characters, or None when neither field has them.
    """
    own = reported.strip().upper()
    if CUSIP.fullmatch(own) and own != "0" * 9:
        return own
    code = isin.strip().upper()
    return code[2:11] if code.startswith("US") and CUSIP.fullmatch(code[2:11]) else None


def business(text: str) -> str | None:
    """Item 1 of a 10-K: the longest span from its heading to the next item's heading.

    Args:
        text: The filing's words, with no markup.

    Returns:
        The section, or None when no span has :data:`BUSINESS_WORDS` words.
    """
    stops = [m.start() for m in _STOP.finditer(text)]
    best = ""
    for head in _START.finditer(text):
        place = bisect.bisect_right(stops, head.end())
        end = stops[place] if place < len(stops) else head.end()  # with no end, no section
        best = max(best, text[head.start() : end], key=len)
    return best.strip() if len(best.split()) >= BUSINESS_WORDS else None


def mentions(text: str, subject: str) -> int:
    """How often a text names a theme.

    Args:
        text: The text.
        subject: The theme.

    Returns:
        The number of matches.
    """
    found = len(TERMS[subject].findall(text))
    if subject == AI:  # the long names in any case, and "AI" in capitals only
        found = len(_ANY_CASE.findall(text)) + len(re.findall(r"\bAI\b", text))
    return found


def sentences(text: str) -> list[str]:
    """A text's sentences.

    Args:
        text: The text.

    Returns:
        The sentences, in their order.
    """
    return [s.strip() for s in _SENTENCE.split(text)]


def role_sentences(item: str, subject: str, firm: str = "") -> list[str]:
    """The sentences that say the firm makes, sells or supplies something in a theme.

    Args:
        item: Item 1 of a 10-K.
        subject: The theme.
        firm: The firm's name at the SEC. Its first word counts as the firm.

    Returns:
        The sentences, each once, in their order.
    """
    first = re.match(r"[A-Za-z]{3,}", firm)
    name = rf"|\b(?i:{first.group()})\b" if first else ""
    does = re.compile(_SUBJECT.replace("{name}", name) + _DOES)
    found = [
        s
        for s in sentences(item)
        if mentions(s, subject) and (does.search(s) or _OWN.search(s)) and not _NOT_ROLE.search(s)
    ]
    return list(dict.fromkeys(found))


def active(weights: Matrix, market: Matrix) -> Matrix:
    """Each fund's weights minus the market's, on the stocks that the fund holds.

    Args:
        weights: Funds by stocks. Each row sums to one.
        market: The market's weight of each stock, which sums to one.

    Returns:
        The differences, with zero where a fund holds nothing.
    """
    held: Matrix = weights > 0
    return np.where(held, weights - market, 0.0)


def vectors(tilts: Matrix, dimensions: int = DIMENSIONS) -> Matrix:
    """A vector for each stock, from a singular value decomposition of the funds' tilts.

    Each fund's row is scaled to length one first, so that no fund's concentration decides.

    Args:
        tilts: Funds by stocks (:func:`active`).
        dimensions: The vectors' length, cut to the matrix's rank limit.

    Returns:
        Stocks by dimensions, each scaled by the square root of its singular value.
    """
    length = np.linalg.norm(tilts, axis=1, keepdims=True)
    unit = np.divide(tilts, length, out=np.zeros_like(tilts), where=length > 0)
    # The funds are far fewer than the stocks, so the small square matrix is enough.
    values, left = np.linalg.eigh(unit @ unit.T)
    top = np.argsort(values)[::-1][: min(dimensions, *unit.shape)]
    sizes = np.sqrt(np.clip(values[top], 0.0, None))
    scale = np.divide(1.0, np.sqrt(sizes), out=np.zeros_like(sizes), where=sizes > 1e-9)
    out: Matrix = (unit.T @ left[:, top]) * scale
    return out


def likeness(stocks: Matrix, weights: Matrix, assets: Matrix) -> Matrix:
    """Each stock's cosine with the theme's vector.

    A fund's vector is its stocks' mean by weight. The theme's is its funds' mean by assets.

    Args:
        stocks: The stocks' vectors.
        weights: The theme funds' weights, funds by stocks.
        assets: Each theme fund's net assets.

    Returns:
        A cosine for each stock, and zero for a stock with no vector.
    """
    centre = (assets / assets.sum()) @ weights @ stocks
    size = np.linalg.norm(stocks, axis=1) * np.linalg.norm(centre)
    top = stocks @ centre
    out: Matrix = np.divide(top, size, out=np.zeros_like(top), where=size > 0)
    return out


def groups(industry: Sequence[str], size: Matrix, number: int = SIZE_GROUPS) -> list[Matrix]:
    """The stocks' positions in each group of one industry and a similar size.

    Args:
        industry: Each stock's industry.
        size: Each stock's market weight.
        number: How many size groups to make over all stocks.

    Returns:
        The positions in each group that has any.
    """
    rank = np.argsort(np.argsort(size, kind="stable"), kind="stable")
    band = rank * number // len(size)
    keys: dict[tuple[str, int], list[int]] = {}
    for place, key in enumerate(zip(industry, band.tolist(), strict=True)):
        keys.setdefault(key, []).append(place)
    return [np.array(places) for places in keys.values()]


def shuffled(weights: Matrix, cells: Sequence[Matrix], rng: np.random.Generator) -> Matrix:
    """The funds' weights with each fund's stocks swapped inside their groups.

    Args:
        weights: Funds by stocks.
        cells: The groups (:func:`groups`).
        rng: The source of chance.

    Returns:
        A new matrix. Each fund keeps its weight in every group, and its own set of weights.
    """
    out = weights.copy()
    for cell in cells:
        out[:, cell] = rng.permuted(weights[:, cell], axis=1)
    return out


def auc(truth: Matrix, score: Matrix, times: Matrix | None = None) -> float:
    """The chance that a firm with a role scores above one without. A tie counts half.

    Args:
        truth: True where a role followed.
        score: The scores.
        times: How often a bootstrap drew each firm. None counts each once.

    Returns:
        The area, or NaN when either class is empty.
    """
    count = np.ones(len(score)) if times is None else times
    _, place = np.unique(score, return_inverse=True)
    yes = np.bincount(place, weights=count * truth)
    no = np.bincount(place, weights=count * ~truth)
    if not yes.sum() or not no.sum():
        return float("nan")
    below = np.cumsum(no) - no
    return float((yes * (below + no / 2)).sum() / (yes.sum() * no.sum()))


def concentration(values: Mapping[str, float]) -> float:
    """The Herdfindahl index of a theme's dollars over stocks.

    Args:
        values: The dollars in each stock.

    Returns:
        From just above 0 to 1, when one stock has every dollar.
    """
    total = sum(values.values())
    return sum((v / total) ** 2 for v in values.values())
