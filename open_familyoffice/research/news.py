"""The numbers of a report's quarter's news: ``gdelt`` counts and event returns (#2435).

The ``research-ticker`` skill puts the quarter's news in ``### The quarter's news``, under
``## 7. This quarter``. ``scripts/ticker_news.py`` prints this module's block, so that the
writer does not count by hand.

A quarter is a UTC calendar quarter. The ``gdelt`` numbers come from the ticker's days with a
mention (:func:`emotions.daily`). The ``_all`` series has only articles and words, with no
emotions, so the ticker is set against it by its share of all articles.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, datetime

from open_familyoffice.data.macro.emotions import EMOTIONS
from open_familyoffice.store.store import Bar

BUSIEST = 5  # the days with the most mentions that the block names
SHARE = 10_000  # the ticker's mentions are given per this many articles of ``_all``


def quarter(day: date) -> str:
    """The UTC calendar quarter of a day, as the reports' ``quarter`` field gives it.

    Args:
        day: The day.

    Returns:
        The quarter, such as ``2026Q4``.
    """
    return f"{day.year}Q{(day.month - 1) // 3 + 1}"


def _day(bar: Bar) -> date:
    """The UTC day of a daily bar.

    Args:
        bar: A bar at a day's start, in UTC.

    Returns:
        The day.
    """
    return datetime.fromisoformat(bar.time).date()


@dataclass(frozen=True)
class Window:
    """One quarter's ``gdelt`` numbers for a ticker."""

    quarter: str  # such as 2026Q4
    days: int  # the days with a mention
    mentions: float  # the articles that mention the ticker
    share: float | None  # mentions per SHARE articles of ``_all`` on those days, or None
    scores: dict[str, float]  # each emotion's words per 1,000 words, over the quarter


def windows(days: Sequence[Bar], articles: Mapping[date, float]) -> list[Window]:
    """The ticker's ``gdelt`` numbers for each quarter with a mention.

    An emotion's score over a quarter weights each day by its words. So the score is the
    quarter's emotion words per 1,000 of its words.

    Args:
        days: The ticker's days, from :func:`emotions.daily`.
        articles: The articles of ``_all`` on each UTC day.

    Returns:
        One window for each quarter, in time order. ``share`` is None when ``_all`` has no
        article on the quarter's days with a mention.
    """
    grouped: dict[str, list[Bar]] = {}
    for bar in days:
        grouped.setdefault(quarter(_day(bar)), []).append(bar)
    found = []
    for label, bars in grouped.items():
        mentions = sum(b.values["mentions"] for b in bars)
        total = sum(articles.get(_day(b), 0.0) for b in bars)
        scored = [b for b in bars if "anger" in b.values]
        words = sum(b.values["words"] for b in scored)
        scores = ({e: sum(b.values[e] * b.values["words"] for b in scored) / words
                   for e in EMOTIONS} if words else {})  # fmt: skip
        found.append(Window(label, len(bars), mentions, SHARE * mentions / total if total else None,
                            scores))  # fmt: skip
    return found


def busiest(days: Sequence[Bar], n: int = BUSIEST) -> list[Bar]:
    """The last quarter's days with the most mentions, most first, the earlier day on a tie.

    Args:
        days: The ticker's days, from :func:`emotions.daily`, in time order.
        n: How many days.

    Returns:
        Up to ``n`` days of the quarter of the last day, or none with no day.
    """
    if not days:
        return []
    last = quarter(_day(days[-1]))
    kept = [b for b in days if quarter(_day(b)) == last]
    return sorted(kept, key=lambda b: (-b.values["mentions"], b.time))[:n]


def articles_by_day(bars: Sequence[Bar]) -> dict[date, float]:
    """The articles of ``_all`` on each UTC day, from its 15-minute bars.

    Args:
        bars: The ``_all`` bars, each with ``articles``.

    Returns:
        Each day's sum.
    """
    found: dict[date, float] = {}
    for bar in bars:
        day = datetime.fromisoformat(bar.time).date()
        found[day] = found.get(day, 0.0) + bar.values.get("articles", 0.0)
    return found


@dataclass(frozen=True)
class Reaction:
    """One event's session and its returns."""

    session: date  # the session that took the news, as the writer names it
    ticker: float | None  # the ticker's close-to-close total return, or None with no bar
    excess: float | None  # that return less the benchmark's, or None when either is missing


def reactions(returns: Mapping[date, float], benchmark: Mapping[date, float],
              sessions: Sequence[date]) -> list[Reaction]:  # fmt: skip
    """Each event session's return, and its return less the benchmark's.

    Args:
        returns: The ticker's total return on each day with a bar.
        benchmark: The benchmark's total return on each day with a bar.
        sessions: The sessions that took the events.

    Returns:
        One reaction for each session, in the order given.
    """
    found = []
    for day in sessions:
        own, other = returns.get(day), benchmark.get(day)
        found.append(Reaction(day, own, None if own is None or other is None else own - other))
    return found


def _pct(value: float | None) -> str:
    """A return as a percentage with two places.

    Args:
        value: The return, or None.

    Returns:
        Such as ``+1.25%``, or ``no bar``.
    """
    return "no bar" if value is None else f"{100 * value:+.2f}%"


def markdown(ticker: str, found: Sequence[Window], top: Sequence[Bar],
             moves: Sequence[Reaction], benchmark: str, last: date | None) -> str:  # fmt: skip
    """The Markdown block of a ticker's quarter's news numbers.

    Args:
        ticker: The ticker's id.
        found: Its quarters (:func:`windows`).
        top: Its busiest days (:func:`busiest`).
        moves: Its event sessions (:func:`reactions`).
        benchmark: The benchmark's id.
        last: The last day with a mention, or None with no day.

    Returns:
        The block, ending in a newline.
    """
    lines = [f"### News numbers: {ticker}", ""]
    if found:
        names = list(EMOTIONS)
        lines += [f"Mentions in `gdelt`, by UTC quarter, to {last}. Share: mentions per "
                  f"{SHARE:,} articles of `_all` on the days with a mention. Emotions: words per"
                  " 1,000 words.", "",
                  "| Quarter | Days | Mentions | Share | " + " | ".join(names) + " |",
                  "|---|---:|---:|---:|" + "---:|" * len(names)]  # fmt: skip
        for w in found:
            share = "-" if w.share is None else f"{w.share:.1f}"
            cells = [f"{w.scores[e]:.2f}" if e in w.scores else "-" for e in names]
            lines.append(f"| {w.quarter} | {w.days} | {w.mentions:,.0f} | {share} | "
                         + " | ".join(cells) + " |")  # fmt: skip
        lines += ["", f"Busiest days of {found[-1].quarter}: " + ", ".join(
            f"{b.time[:10]} ({b.values['mentions']:,.0f})" for b in top) + ".", ""]  # fmt: skip
    else:
        lines += ["`gdelt` has no mention of this ticker.", ""]
    if moves:
        lines += [f"| Session | Return | Less {benchmark} |", "|---|---:|---:|"]
        lines += [f"| {m.session} | {_pct(m.ticker)} | {_pct(m.excess)} |" for m in moves]
        lines.append("")
    return "\n".join(lines)
