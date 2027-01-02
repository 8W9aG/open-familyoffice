"""The dependency graph's members: which series, at what frequency, and how each changes (#572).

There is one graph, over every registered ticker (:func:`graph`). Its members come from the
registry, so a new ticker joins the next build. Each member's frequency and transform come
from a rule: a Yahoo series is daily, and a FRED series takes its entry in :data:`FRED`.
:data:`MACRO` keeps the first graph's 33 members, so its stored builds stay readable.
``graphs.py`` builds a graph from these members.
"""

from __future__ import annotations

from dataclasses import dataclass

from open_familyoffice.units import Registry, Source

# The frequencies a member can have, slowest first. A pair is tested at the slower one.
FREQUENCIES = ("quarterly", "monthly", "weekly", "daily")
TRANSFORMS = ("log", "diff")  # a log change, or a plain difference
NAME = "all"  # the one graph's name in the store and the ledger, over every ticker (#572)


@dataclass(frozen=True)
class Member:
    """One series of a graph.

    Attributes:
        source: The series: a dataset and its symbol.
        frequency: How often it has a new value, one of :data:`FREQUENCIES`.
        transform: How a change is taken, one of :data:`TRANSFORMS`. "log" for prices and
            levels that stay above 0, "diff" for rates, spreads and prices that can fall
            below 0.
    """

    source: Source
    frequency: str
    transform: str = "log"

    @property
    def key(self) -> str:
        """The member's name in an edge, such as "fred/DGS10"."""
        return f"{self.source.dataset}/{self.source.symbol}"


@dataclass(frozen=True)
class Graph:
    """A dependency graph's members.

    Attributes:
        name: Its name in the store, such as "macro".
        members: Its series.
    """

    name: str
    members: tuple[Member, ...]


def _fred(symbol: str, frequency: str, transform: str = "log") -> Member:  # pragma: no mutate
    """A FRED series as a member.

    Args:
        symbol: FRED's id.
        frequency: Its frequency.
        transform: Its transform.

    Returns:
        The member.
    """
    # MACRO calls this at import, before mutmut switches a mutant on. A test checks MACRO.
    return Member(Source("fred", symbol), frequency, transform)  # pragma: no mutate


def _yahoo(symbol: str, transform: str = "log") -> Member:  # pragma: no mutate
    """A daily Yahoo series as a member.

    Args:
        symbol: Yahoo's symbol.
        transform: Its transform.

    Returns:
        The member.
    """
    # MACRO calls this at import, before mutmut switches a mutant on. A test checks MACRO.
    return Member(Source("yahoo-finance", symbol), "daily", transform)  # pragma: no mutate


# The first graph's 33 members, from the maintainer's post (docs/literature/economic-causality.md).
# Its builds are kept as "macro", and the paper reads them (#572 replaces it with GRAPH).
# The post groups ^IRX with the macro series, but it is Yahoo's 13-week bill yield.
MACRO = Graph("macro", (
        _fred("BAMLH0A0HYM2", "daily", "diff"), _fred("CPIAUCSL", "monthly"),
        _fred("DCOILWTICO", "daily", "diff"), _fred("DGS10", "daily", "diff"),
        _fred("DTWEXBGS", "daily"), _fred("FEDFUNDS", "monthly", "diff"),
        _fred("GDP", "quarterly"), _fred("INDPRO", "monthly"), _fred("M2SL", "monthly"),
        _fred("T10Y2Y", "daily", "diff"), _fred("T10YIE", "daily", "diff"),
        _fred("TRFVOLUSM227NFWA", "monthly"), _fred("UNRATE", "monthly", "diff"),
        _fred("VIXCLS", "daily"), _yahoo("^IRX", "diff"),
        *(_yahoo(s) for s in ("BITO", "BTC-USD")), _yahoo("CL=F", "diff"),
        *(_yahoo(s) for s in ("EEM", "ETH-USD", "EURUSD=X", "GC=F", "HG=F", "HYG", "IWM",
                              "QQQ", "SI=F", "SMH", "SPY", "SPYD", "TLT", "USDJPY=X", "VNQ")),
))  # fmt: skip


# Each FRED series' frequency and transform, from FRED's own series (#572). A ticker from FRED
# joins the graph only with an entry here, so none joins with a guessed frequency. A test fails
# on a registered FRED ticker with none. A rate, a spread or a series that can reach 0 or below
# takes a plain difference.
FRED = {
    "BAMLH0A0HYM2": ("daily", "diff"), "BAA10Y": ("daily", "diff"),
    **{f"BAML{c}": ("daily", "diff") for c in (
        "C0A0CM", "C0A1CAAA", "C0A2CAA", "C0A3CA", "C0A4CBBB", "H0A1HYBB", "H0A2HYB", "H0A3HYC",
        "HE00EHYIOAS")},
    "CP0000EZ19M086NEST": ("monthly", "log"),
    "CPIAUCSL": ("monthly", "log"), "DCOILWTICO": ("daily", "diff"),
    "DGS1MO": ("daily", "diff"), "DGS3MO": ("daily", "diff"),
    "DGS1": ("daily", "diff"), "DGS2": ("daily", "diff"), "DGS3": ("daily", "diff"),
    "DFII10": ("daily", "diff"), "DGS5": ("daily", "diff"), "DGS10": ("daily", "diff"),
    "DRTSCILM": ("quarterly", "diff"), "DTB3": ("daily", "diff"),
    "ECBDFR": ("daily", "diff"),
    "DTWEXBGS": ("daily", "log"), "FEDFUNDS": ("monthly", "diff"), "FINCP": ("weekly", "log"),
    "GDP": ("quarterly", "log"), "GDPC1": ("quarterly", "log"),
    "GASREGW": ("weekly", "log"), "GDPNOW": ("quarterly", "diff"),
    "ICSA": ("weekly", "log"), "CCSA": ("weekly", "log"), "NFCI": ("weekly", "diff"),
    "IPN213111S": ("monthly", "log"),
    "INDPRO": ("monthly", "log"), "M2SL": ("monthly", "log"), "PAYEMS": ("monthly", "log"),
    "RRSFS": ("monthly", "log"), "PCEC96": ("monthly", "log"),
    "ADPMNUSNERSA": ("monthly", "log"),
    "T10Y2Y": ("daily", "diff"),
    "T3MFF": ("daily", "diff"),
    "T10Y3M": ("daily", "diff"),
    "T5YIE": ("daily", "diff"), "T10YIE": ("daily", "diff"), "TREAST": ("weekly", "log"),
    "WSHOMCB": ("weekly", "diff"),
    "NFCINONFINLEVERAGE": ("weekly", "diff"),
    "TRFVOLUSM227NFWA": ("monthly", "log"),
    # The real effective exchange rates of the BIS (#5079).
    **{f"RB{c}BIS": ("monthly", "log") for c in ("AU", "CA", "CH", "GB", "JP", "NZ", "XM")},
    "UNRATE": ("monthly", "diff"), "VIXCLS": ("daily", "log"),
    "VXVCLS": ("daily", "log"), "USEPUINDXD": ("daily", "log"),
    **{f"DEX{c}": ("daily", "log") for c in ("BZUS", "CAUS", "CHUS", "DNUS", "JPUS", "NOUS", "SDUS",
                                             "SZUS", "USAL", "USEU", "USNZ", "USUK")},
    **{f"IR3TIB01{c}M156N": ("monthly", "diff") for c in ("AU", "CA", "CH", "DK", "EZ", "GB",
                                                          "JP", "NO", "NZ", "SE", "US")},
}  # fmt: skip
# Yahoo series that can reach 0 or below, so take a plain difference: a yield and crude oil.
YAHOO_DIFF = ("^IRX", "CL=F")
READ = ("yahoo-finance", "fred")  # the datasets whose series the graph reads


def members(registry: Registry) -> tuple[tuple[Member, ...], list[str]]:
    """The graph's members: every registered ticker, by its first source (#572).

    A Yahoo series is daily. A FRED series has its frequency from :data:`FRED`, and one with
    no entry there is left out, not guessed. A ticker of another dataset, such as an event
    calendar, isn't a level the graph can read.

    Args:
        registry: The registry.

    Returns:
        The members, and each ticker left out as "ticker: why".
    """
    found, skipped = [], []
    for t in registry.tickers.values():
        src = t.sources[0]
        if src.dataset not in READ:
            skipped.append(f"{t.id}: {src.dataset} isn't a series the graph reads")
        elif src.dataset == "fred" and src.symbol not in FRED:
            skipped.append(f"{t.id}: no frequency for {src.symbol} in graphs.FRED")
        elif src.dataset == "fred":
            found.append(Member(src, *FRED[src.symbol]))
        else:
            found.append(Member(src, "daily", "diff" if src.symbol in YAHOO_DIFF else "log"))
    return tuple(found), skipped


def graph(registry: Registry) -> Graph:
    """The one graph, over every ticker the graph reads (#572).

    Args:
        registry: The registry.

    Returns:
        The graph, named :data:`NAME`.
    """
    return Graph(NAME, members(registry)[0])
