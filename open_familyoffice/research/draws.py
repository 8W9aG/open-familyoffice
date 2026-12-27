"""Research draw selection, held tickers, steps and report-idea suggestions (#1706)."""

from __future__ import annotations

import json
import random
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.research import reports as ticker_reports
from open_familyoffice.research.reports import MISSING, STALE, Report, ideas, quarter_key
from open_familyoffice.sizing.passive import researched
from open_familyoffice.units import UNREPORTED, Registry

RESEARCH = "research"  # the kind of a draw that researches one ticker (#1706)


def used(registry: Registry) -> set[str]:
    """The tickers that a strategy trades or reads, and so a portfolio holds.

    A passive strategy doesn't count, because it researches nothing (#3933).

    Args:
        registry: The registry.

    Returns:
        The tickers' ids.
    """
    tested = researched(registry)
    read = {s for strategy in tested for s in strategy.datasets}
    traded = {t for strategy in tested for t in strategy.tickers}
    referenced = {t for strategy in tested for t in strategy.reads}
    return traded | referenced | {t.id for t in registry.tickers.values() if read & set(t.sources)}


def choose(
    rng: random.Random,
    registry: Registry,
    now: datetime,
    reports: Mapping[str, Report],
    taken: set[str],
    claimed_weight: float,
) -> tuple[str, str, str] | None:
    """Choose a research draw's ticker, mode and market, in tiers (#1706).

    The tiers come in this order: no report, then a stale report with the oldest quarter
    first. Inside each, a ticker that a strategy or portfolio uses (:func:`used`) comes
    before others. Inside the first tier with a ticker the choice is random, and a ticker
    that a recent research draw holds weighs ``claimed_weight``. A ticker in
    :data:`units.UNREPORTED` is never drawn. A painting has a few stated values (#1710), and an
    NFT collection has no price at which anyone could trade (#1711). A launchpad has counts of
    its tokens, with no price (#1713).

    Args:
        rng: The draw's random generator.
        registry: The registry.
        now: The draw's time.
        reports: The research reports, by ticker.
        taken: The tickers that recent research draws hold (:func:`held_tickers`).
        claimed_weight: Weight multiplier for tickers in ``taken``.

    Returns:
        ``(ticker, mode, market)``, or None when every ticker has a fresh report.
    """
    busy = used(registry)
    tiers: dict[tuple[int, tuple[int, int], bool], list[str]] = {}
    for ticker in sorted(registry.tickers):
        if registry.tickers[ticker].market in UNREPORTED:
            continue
        found = ticker_reports.state(ticker, reports, now)
        if found == MISSING:
            tiers.setdefault((0, (0, 0), ticker not in busy), []).append(ticker)
        elif found == STALE:
            key = quarter_key(reports[ticker].quarter)
            tiers.setdefault((1, key, ticker not in busy), []).append(ticker)
    if not tiers:
        return None
    first = tiers[min(tiers)]
    unit = rng.choices(first, [claimed_weight if t in taken else 1.0 for t in first])[0]
    mode = "explore" if unit not in reports else "revise"
    return unit, mode, registry.tickers[unit].market


def held_tickers(drawn: Iterable[dict[str, Any]], now: datetime, claim_days: int) -> set[str]:
    """The tickers that research draws of the last ``claim_days`` hold (#1706).

    Args:
        drawn: The ledger's entries.
        now: The time of the new draw.
        claim_days: How many days a draw holds its ticker.

    Returns:
        Each recent research draw's ticker.
    """
    since = now - timedelta(days=claim_days)
    return {e["unit"] for e in drawn
            if datetime.fromisoformat(e["drawn_at"]) >= since
            and e["kind"] == RESEARCH}  # fmt: skip


def market_ideas(
    registry: Registry, market: str, reports: Mapping[str, Report], limit: int
) -> list[str]:
    """Strategy ideas from ticker research reports on ``market``, each with its ``data_through``.

    Args:
        registry: The registry.
        market: The market drawn for an explore strategy.
        reports: The research reports, by ticker.
        limit: Maximum number of ideas to return.

    Returns:
        Formatted idea strings, in ticker order, up to ``limit``.
    """
    out: list[str] = []
    for ticker in sorted(reports):
        unit = registry.tickers.get(ticker)
        if unit is None or unit.market != market:
            continue
        report = reports[ticker]
        for idea in ideas(report):
            out.append(f"{ticker} (data_through {report.data_through}): {idea}")
            if len(out) >= limit:
                return out
    return out


def steps(draw_id: str, branch: str, ledger_file: Path, mode: str, ticker: str) -> list[str]:
    """A research draw's steps (#1706): claim it, read the numbers, write the report.

    Args:
        draw_id: The draw's id.
        branch: Its git branch name.
        ledger_file: Path to its ledger JSON file.
        mode: ``"explore"`` for a new report or ``"revise"`` for a stale renewal.
        ticker: The ticker to research.

    Returns:
        The steps, in order.
    """
    report = ticker_reports.REPORTS / f"{ticker}.md"
    read = (f"read {report}, the stale report: check each claim, and write each section again"
            if mode == "revise" else
            f"read registry/tickers/{ticker}.yaml, its datasets, and each strategy and "
            "portfolio that uses it")  # fmt: skip
    return [
        f"git fetch origin && git switch -c {branch} origin/main",
        f"git add {ledger_file} && git commit -m 'Claim {draw_id}' && "
        f"git push -u origin {branch} && "
        f"gh pr create --draft --title '{draw_id}: research report on {ticker}'",
        f"run: uv run python scripts/ticker_profile.py {ticker}, and read its numbers block: "
        "don't compute those numbers again",
        read,
        f"write {report} with the research-ticker skill: the front matter, the seven "
        "sections, and each idea with its data_through",
        "land it with the land-experiment skill",
    ]


EDGE_STEP = (
    "A rule that rests on one names it in `edges` with its graph, and sets `source` with "
    "`published` at its build's date"
)  # an explore draw's step on graph edges (#2456)


def unit_steps(
    draw_id: str,
    branch: str,
    ledger_file: Path,
    kind: str,
    unit_name: str | None,
    suggestions: Mapping[str, list[str]],
) -> list[str]:
    """A strategy or portfolio draw's steps, with exact commands and files filled in.

    Args:
        draw_id: The draw's id.
        branch: Its git branch name.
        ledger_file: Path to its ledger JSON file.
        kind: ``"strategies"`` or ``"portfolios"``.
        unit_name: Unit id to revise, or None for an explore draw.
        suggestions: Suggestions dict for an explore draw.

    Returns:
        The steps, in order.
    """
    # A revision is a new unit, so the old unit's result stays published (#1217).
    unit = "<id>"
    run = (f"uv run python scripts/backtest.py {unit}" if kind == "strategies" else
           f"uv run open-familyoffice evaluate-portfolio {unit} --store <folder>")  # fmt: skip
    read = (f"registry/{kind}/{unit_name}.yaml and registry/{kind}/{unit_name}.md: address "
            "what failed there, as a new trial in the same family" if unit_name else
            f"the suggestions: {json.dumps(suggestions)}")  # fmt: skip
    if unit_name is None and suggestions.get("edges"):  # a graph edge is optional (#2456)
        read += ". An edge is a hypothesis, not a result. " + EDGE_STEP
    family = ("" if unit_name is None or kind != "strategies" else
              f" with `family:` naming the root of {unit_name}'s family: {unit_name}'s own "
              f"`family`, or {unit_name} when it has none")  # fmt: skip
    return [
        f"git fetch origin && git switch -c {branch} origin/main",
        f"read {read}",
        f"write the thesis in registry/{kind}/{unit}.md before any test: the claim, the "
        "mechanism, its sources, the exact rule, the result expected and what refutes it",
        f"git add {ledger_file} registry/{kind}/{unit}.md && "
        f"git commit -m 'Claim {draw_id}' && git push -u origin {branch} && "
        f"gh pr create --draft --title '{draw_id}: <thesis>'",
        f"write registry/{kind}/{unit}.yaml as a spec{family}, then run: {run}",
        f"write up the result in registry/{kind}/{unit}.md, whatever it is, and open a "
        "literature issue for each new source",
        "land it with the land-experiment skill",
    ]
