"""Form 10 section parsing for spin-off incentive plans and pro forma debt (#881).

Greenblatt's spin-off rule (``docs/literature/stock-market-genius.md``) checks the Form 10
first for insiders' incentive plans and debt moved onto the spinco. This module uses
:func:`open_familyoffice.filings.section` (#568) to isolate those sections and extract:

- :data:`INCENTIVE_SHARE`: equity share reserved for the spinco's incentive plan. It reads
  a direct percentage of outstanding shares, or divides authorized shares by expected shares.
- :data:`PRO_FORMA_DEBT`: pro forma total debt in USD from the Capitalization or Pro Forma
  Balance Sheet tables. It falls back to Description of Material or Certain Indebtedness.
- :data:`DEBT_TO_EQUITY` and :data:`DEBT_TO_ASSETS`: pro forma debt over pro forma total
  equity and total assets. Each field is emitted only when its denominator is positive.
"""

from __future__ import annotations

import re

from open_familyoffice import filings

INCENTIVE_SHARE = "incentive share"  # fraction of spinco equity reserved for incentive plans
PRO_FORMA_DEBT = "pro forma debt"  # pro forma total debt moved to the spinco, in USD
DEBT_TO_EQUITY = "debt to equity"  # pro forma debt divided by pro forma total equity
DEBT_TO_ASSETS = "debt to assets"  # pro forma debt divided by pro forma total assets

MIN_SECTION_WORDS = 40  # skips TOC entries while keeping compact Capitalization tables
_NO_OPEN = r"(?<!“)(?<!“ )(?<!\")(?<!\" )"
_NO_CLOSE = r"(?!\s*[”\"])"

# Each Form 10 section's (start, end) heading patterns for :func:`filings.section`.
FORM10_SECTIONS: dict[str, tuple[str, str]] = {
    "capitalization": (
        _NO_OPEN + r"\bCAPITALIZATION\s+(?:The\s+(?:following|table)|As\s+of|Set\s+forth)",
        _NO_OPEN
        + r"(?-i:\b(?:UNAUDITED\s+PRO\s+FORMA|Unaudited\s+Pro\s+Forma|SELECTED\s+HISTORICAL|"
        + r"Selected\s+Historical|DIVIDEND\s+POLICY|Dividend\s+Policy)\b)"
        + _NO_CLOSE,
    ),
    "pro_forma": (
        _NO_OPEN
        + r"\b(?:UNAUDITED\s+PRO\s+FORMA\s+(?:CONDENSED\s+)?COMBINED\s+)?"
        + r"(?:BALANCE\s+SHEET|STATEMENT\s+OF\s+FINANCIAL\s+POSITION)\s*(?:[–-]\s*)?"
        + r"As\s+of\s+[A-Z][a-z]+\s+\d{1,2},\s+\d{4}"
        + r"(?=\s+(?:\(\s*\$?\s*(?:dollar\s+amounts\s+|dollars\s+)?(?:in\s+)?(?:millions|thousands|"
        + r"billions)|Historical|Actual|Transaction))"
        + r"(?=.{0,260}\bPro\s+Forma\b)",
        r"\b(?:See\s+accompanying\s+notes|The\s+accompanying\s+notes|"
        + r"NOTES\s+TO\s+(?:THE\s+)?UNAUDITED\s+PRO\s+FORMA|"
        + r"UNAUDITED\s+PRO\s+FORMA\s+(?:CONDENSED\s+)?COMBINED\s+STATEMENT\s+OF\s+"
        + r"(?:OPERATIONS|INCOME|EARNINGS))\b",
    ),
    "indebtedness": (
        _NO_OPEN
        + r"\bDESCRIPTION\s+OF\s+(?:CERTAIN\s+|MATERIAL\s+)?INDEBTEDNESS\b"
        + r"(?!\s*[”\".,;]|\s*\d+\b)",
        _NO_OPEN
        + r"\b(?:DESCRIPTION\s+OF\s+(?:[A-Za-z0-9’'.&,\s]{0,60}?)\s*CAPITAL\s+STOCK|"
        + r"SECURITY\s+OWNERSHIP|WHERE\s+YOU\s+CAN\s+FIND|"
        + r"INDEX\s+TO\s+(?:THE\s+)?(?:COMBINED\s+)?FINANCIAL)\b"
        + _NO_CLOSE,
    ),
    "incentive_plan": (
        r"(?<!the )(?<!The )"
        + _NO_OPEN
        + r"\b(?:(?:20|19)\d{2}\s+)?(?:LONG[- ]TERM|STOCK|EQUITY|OMNIBUS)\s+"
        + r"(?:STOCK\s+|EQUITY\s+)?INCENTIVE\s+(?:COMPENSATION\s+)?PLAN\b"
        + r"(?!\s*(?:Awards|Compensation|[”\"),.;(—–-]|\d+\b))"
        + r"(?=.{0,260}\b(?:adopt|effective|summary|principal\s+terms|material\s+terms|"
        + r"Share\s+Reserve|Authorized\s+Shares|Aggregate\s+Share))",
        _NO_OPEN
        + r"\b(?:EMPLOYEE\s+STOCK\s+PURCHASE\s+PLAN|SEVERANCE\s+AND\s+LONG[- ]TERM|"
        + r"EXECUTIVE\s+SEVERANCE\s+PLAN|DIRECTOR\s+COMPENSATION|CERTAIN\s+RELATIONSHIPS|"
        + r"SECURITY\s+OWNERSHIP|THE\s+SEPARATION\s+AND\s+DISTRIBUTION|"
        + r"DESCRIPTION\s+OF\s+(?:CERTAIN\s+|MATERIAL\s+)?INDEBTEDNESS|"
        + r"INDEX\s+TO\s+(?:THE\s+)?(?:COMBINED\s+)?FINANCIAL)\b"
        + _NO_CLOSE,
    ),
}

_UNITS = {"thousand": 1e3, "thousands": 1e3, "million": 1e6, "millions": 1e6,
          "billion": 1e9, "billions": 1e9}  # fmt: skip
_SCALE_HEADER = re.compile(
    r"(?:\bin\s+|\(\$?\s*(?:dollar\s+amounts\s+in\s+|dollars\s+in\s+)?|\(\s*)"
    r"(thousands|millions|billions)\b",
    re.I,
)
# Token inside a financial table row: dollar sign, footnote/note ref, negative, number, or dash.
_CELL_TOKEN = re.compile(
    r"\s*(?:"
    r"\$"
    r"|\([a-zA-Z0-9]+\s*\)(?:\s*,\s*\([a-zA-Z0-9]+\s*\))*"
    r"|\(\s*(?P<neg>\d[\d,]*(?:\.\d+)?)\s*\)"
    r"|(?P<pos>\d[\d,]*(?:\.\d+)?)"
    r"|(?P<dash>[—–-])"
    r"|(?P<blank>\[\s*[●•]\s*\])"
    r"|[A-Z](?=\s|$)"
    r")"
)
_LABEL_SUFFIX = r"(?:\s*\([a-zA-Z0-9]+\s*\))?\s*:?"

_TOTAL_DEBT_ROW = re.compile(r"\bTotal\s+(?:debt|indebtedness)\b" + _LABEL_SUFFIX, re.I)
_SHORT_DEBT_ROW = re.compile(
    r"\b(?:Current\s+(?:portion|maturities)\s+of\s+long[- ]term\s+debt|"
    r"Notes\s+payable\s+and\s+short[- ]term\s+(?:borrowings|debt)|"
    r"Short[- ]term\s+(?:borrowings|debt))\b" + _LABEL_SUFFIX,
    re.I,
)
_LONG_DEBT_ROW = re.compile(
    r"(?<!portion of )(?<!maturities of )\bLong[- ]term\s+debt\b" + _LABEL_SUFFIX,
    re.I,
)
_TOTAL_EQUITY_ROW = re.compile(
    r"\bTotal\s+(?:(?:stockholders|shareholders|shareowner|shareholder|stockholder)[’']?s?\s+)?"
    r"equity\b" + _LABEL_SUFFIX,
    re.I,
)
_TOTAL_CAP_ROW = re.compile(r"\bTotal\s+capitalization\b" + _LABEL_SUFFIX, re.I)
_TOTAL_ASSETS_ROW = re.compile(r"\bTotal\s+assets\b" + _LABEL_SUFFIX, re.I)

_AMOUNT = r"(?P<num>\d[\d,]*(?:\.\d+)?)\s*(?P<unit>billion|million|thousand)?"
_MONEY = r"\$\s*" + _AMOUNT

# Indebtedness section fallback patterns: total stated debt first, then funded debt facilities.
_INDEBT_TOTAL = (
    re.compile(
        _MONEY + r"\s+(?:in|of)\s+(?:total|outstanding|aggregate)\s+(?:debt|indebtedness)\b",
        re.I,
    ),
    re.compile(
        r"\b(?:total|outstanding)\s+(?:debt|indebtedness)\s+of\s+(?:approximately\s+|about\s+)?"
        + _MONEY,
        re.I,
    ),
)
_INDEBT_FUNDED = (
    re.compile(
        r"\b(?<!delayed draw )term\s+loan(?:\s+[A-Z])?\s+facility\s+in\s+(?:the\s+|an\s+)?"
        r"(?:anticipated\s+)?(?:aggregate\s+)?principal\s+amount\s+of\s+(?:up\s+to\s+)?" + _MONEY,
        re.I,
    ),
    re.compile(
        _MONEY + r"\s+(?:aggregate\s+principal\s+amount\s+of\s+)?"
        r"(?:senior\s+(?:unsecured\s+|secured\s+)?notes|term\s+loan\b)",
        re.I,
    ),
)

# Direct percentage of spinco shares reserved under the incentive plan.
_PLAN_PERCENT = re.compile(
    r"(?:not\s+exceed(?:\s*,\s*in\s+the\s+aggregate\s*,)?|equal\s+to|up\s+to|"
    r"approximately|aggregate\s+of|reserved[^.]{0,40}?)\s+"
    r"(?P<pct>\d+(?:\.\d+)?)\s*(?:%|percent)\s+of\s+"
    r"(?:the\s+|our\s+)?(?:total\s+|issued\s+and\s+)?(?:shares|common\s+(?:stock|shares))",
    re.I,
)
# Absolute number of shares reserved under the incentive plan.
_PLAN_SHARES = (
    re.compile(
        r"\b(?:maximum|aggregate|total|initial)\s+number\s+of\s+shares\s+of\s+[^.]{0,100}?"
        r"(?:Plan|LTIP)[^.]{0,60}?(?:is|will\s+be|shall\s+not\s+exceed)\s+"
        r"(?:approximately\s+|up\s+to\s+)?" + _AMOUNT,
        re.I,
    ),
    re.compile(
        r"\b(?:authorize|reserve)s?\s+(?:the\s+issuance\s+of\s+)?(?:a\s+number\s+of\s+)?"
        r"shares\s+of\s+[^.]{0,80}?common\s+(?:stock|shares)\s+"
        r"(?:equal\s+to\s+(?:the\s+sum\s+of\s+)?|of\s+)?"
        r"(?:approximately\s+|up\s+to\s+)?" + _AMOUNT,
        re.I,
    ),
    re.compile(
        _AMOUNT + r"\s+shares\s+of\s+[^.]{0,60}?common\s+(?:stock|shares)\s+"
        r"(?:are\s+|will\s+be\s+)?(?:reserved|authorized|available)\s+for\s+(?:issuance|grant)",
        re.I,
    ),
)
# Expected spinco common shares outstanding after the distribution (excludes parent shares).
_OUTSTANDING_SHARES = (
    re.compile(
        r"\bexpect(?:s)?\s+(?:that\s+(?:we|it|[A-Z][A-Za-z0-9& ]{1,40})\s+)?(?:will|to)\s+have\s+"
        r"(?:an\s+aggregate\s+of\s+)?(?:approximately\s+|about\s+)?"
        + _AMOUNT
        + r"\s+shares\s+of\s+(?:our\s+|its\s+|[^.]{0,40}?\s+)?common\s+(?:stock|shares)",
        re.I,
    ),
    re.compile(
        r"\b(?:expect(?:s)?|estimate(?:s)?)\s+that\s+(?:approximately\s+|about\s+)?"
        + _AMOUNT
        + r"\s+shares\s+of\s+(?:our\s+|its\s+|[^.]{0,40}?\s+)?common\s+(?:stock|shares)\s+"
        r"will\s+be\s+(?:issued\s+and\s+)?outstanding",
        re.I,
    ),
    re.compile(
        r"\bwill\s+have\s+outstanding\s+(?:an\s+aggregate\s+of\s+)?"
        r"(?:approximately\s+|about\s+)?"
        + _AMOUNT
        + r"\s+shares\s+of\s+(?:our\s+|its\s+)?common\s+(?:stock|shares)",
        re.I,
    ),
)


def _scaled(match: re.Match[str]) -> float:
    """Convert a matched ``num`` and optional ``unit`` (thousand/million/billion) into a float.

    Args:
        match: Regex match containing ``num`` and optional ``unit`` groups.

    Returns:
        The numeric value in base units (dollars or shares).
    """
    value = float(match.group("num").replace(",", ""))
    unit = match.group("unit")
    return value * _UNITS[unit.lower()] if unit else value


def _table_scale(section_text: str) -> float:
    """Read the unit multiplier (1e3, 1e6, 1e9, or 1.0) from a table's header.

    Args:
        section_text: The Capitalization or Pro Forma Balance Sheet section text.

    Returns:
        The multiplier for numbers in the table.
    """
    found = _SCALE_HEADER.search(section_text)
    return _UNITS[found.group(1).lower()] if found else 1.0


def _pro_forma_cell(section_text: str, label: re.Pattern[str]) -> float | None:
    """Read the rightmost (Pro Forma) column value of the first matching row in a table.

    Requires at least two numeric or dash cells (Historical and Pro Forma). Returns None if
    a blank placeholder (``[●]``) ends the row, so historical values are never misread.

    Args:
        section_text: The Capitalization or Pro Forma Balance Sheet section text.
        label: Pattern matching the row's label.

    Returns:
        The pro forma value scaled to USD, or None if not found or blank.
    """
    scale = _table_scale(section_text)
    for hit in label.finditer(section_text):
        pos = hit.end()
        values: list[float] = []
        while token := _CELL_TOKEN.match(section_text, pos):
            pos = token.end()
            if token.group("blank"):
                values.clear()
                break
            if token.group("neg"):
                values.append(-float(token.group("neg").replace(",", "")))
            elif token.group("pos"):
                values.append(float(token.group("pos").replace(",", "")))
            elif token.group("dash"):
                values.append(0.0)
        if len(values) >= 2:
            return values[-1] * scale
    return None


def sections(words: str) -> dict[str, str]:
    """Extract the Form 10 sections needed for incentive plan and pro forma debt analysis.

    Uses :func:`open_familyoffice.filings.section` (#568) with :data:`MIN_SECTION_WORDS`.

    Args:
        words: The Form 10 information statement's plain text.

    Returns:
        Found sections keyed by name (``capitalization``, ``pro_forma``, ``indebtedness``,
        ``incentive_plan``).
    """
    parts: dict[str, str] = {}
    for name, (start, end) in FORM10_SECTIONS.items():
        found = filings.section(words, start, end, min_words=MIN_SECTION_WORDS)
        if found:
            parts[name] = found
    return parts


def _table_debt(section_text: str) -> float | None:
    """Read pro forma total debt from a Capitalization or Pro Forma Balance Sheet section.

    Prefers an explicit Total debt or Total indebtedness row. Otherwise sums the short-term
    (current portion) and long-term debt rows that appear.

    Args:
        section_text: A Capitalization or Pro Forma Balance Sheet section.

    Returns:
        Pro forma total debt in USD, or None when no debt row is populated.
    """
    total = _pro_forma_cell(section_text, _TOTAL_DEBT_ROW)
    if total is not None and total >= 0:
        return total
    short = _pro_forma_cell(section_text, _SHORT_DEBT_ROW)
    long = _pro_forma_cell(section_text, _LONG_DEBT_ROW)
    parts = [v for v in (short, long) if v is not None and v >= 0]
    return sum(parts) if parts else None


def _indebtedness_debt(section_text: str) -> float | None:
    """Fallback: read expected or funded separation debt from Description of Indebtedness.

    Prefers an explicit total or outstanding debt statement. Otherwise takes the first
    funded term loan or senior notes principal, ignoring revolving credit facilities.

    Args:
        section_text: The Description of Material/Certain Indebtedness section.

    Returns:
        Stated separation debt in USD, or None when not found.
    """
    for pattern in _INDEBT_TOTAL:
        hit = pattern.search(section_text)
        if hit:
            return _scaled(hit)
    for pattern in _INDEBT_FUNDED:
        hit = pattern.search(section_text)
        if hit:
            return _scaled(hit)
    return None


def _outstanding_shares(words: str) -> float | None:
    """Read the spinco's expected post-distribution common shares outstanding.

    Args:
        words: The Form 10 information statement's plain text.

    Returns:
        Expected share count, or None when not stated.
    """
    for pattern in _OUTSTANDING_SHARES:
        hit = pattern.search(words)
        if hit:
            count = _scaled(hit)
            if count > 0:
                return count
    return None


def incentive_share(words: str, plan: str) -> float | None:
    """Extract the fraction of spinco equity reserved for the spinco's incentive plan.

    Reads the direct percentage when stated as a percent of outstanding common stock.
    Otherwise divides the plan's authorized shares by expected post-distribution shares.

    Args:
        words: The full Form 10 text (for expected spinco shares outstanding).
        plan: The extracted ``incentive_plan`` section.

    Returns:
        Reserved equity fraction strictly between 0 and 1, or None when absent or blank.
    """
    percent = _PLAN_PERCENT.search(plan)
    if percent:
        share = float(percent.group("pct")) / 100.0
        return share if 0 < share < 1 else None
    for pattern in _PLAN_SHARES:
        hit = pattern.search(plan)
        if hit:
            reserved = _scaled(hit)
            outstanding = _outstanding_shares(words)
            if outstanding and 0 < reserved < outstanding:
                return reserved / outstanding
    return None


def debt_metrics(found: dict[str, str]) -> dict[str, float]:
    """Compute pro forma debt and debt ratios from extracted Form 10 sections.

    Args:
        found: Sections returned by :func:`sections`.

    Returns:
        Any of :data:`PRO_FORMA_DEBT`, :data:`DEBT_TO_EQUITY`, and :data:`DEBT_TO_ASSETS`
        that the sections state.
    """
    cap = found.get("capitalization")
    pro_forma = found.get("pro_forma")
    indebt = found.get("indebtedness")

    # Prefer pro forma table carrying debt so debt, equity, and assets share one basis.
    debt: float | None = None
    for text_block in (cap, pro_forma):
        if text_block and debt is None:
            debt = _table_debt(text_block)
    if debt is None and indebt:
        debt = _indebtedness_debt(indebt)
    if debt is None:
        return {}

    # Derive equity from Total capitalization when a Capitalization table omits Total equity.
    metrics: dict[str, float] = {PRO_FORMA_DEBT: debt}
    equity: float | None = None
    for text_block in (cap, pro_forma):
        if text_block and equity is None:
            equity = _pro_forma_cell(text_block, _TOTAL_EQUITY_ROW)
    if equity is None and cap:
        total_cap = _pro_forma_cell(cap, _TOTAL_CAP_ROW)
        if total_cap is not None:
            equity = total_cap - debt
    if equity is not None and equity > 0:
        metrics[DEBT_TO_EQUITY] = debt / equity

    assets = _pro_forma_cell(pro_forma, _TOTAL_ASSETS_ROW) if pro_forma else None
    if assets is not None and assets > 0:
        metrics[DEBT_TO_ASSETS] = debt / assets
    return metrics


def extract(words: str) -> dict[str, float]:
    """Extract incentive plan share and pro forma debt fields from a Form 10's sections.

    Args:
        words: The Form 10 information statement's plain text.

    Returns:
        Dictionary containing any found subset of :data:`INCENTIVE_SHARE`,
        :data:`PRO_FORMA_DEBT`, :data:`DEBT_TO_EQUITY`, and :data:`DEBT_TO_ASSETS`.
    """
    parts = sections(words)
    if not parts:
        return {}
    out = debt_metrics(parts)
    if "incentive_plan" in parts:
        share = incentive_share(words, parts["incentive_plan"])
        if share is not None:
            out[INCENTIVE_SHARE] = share
    return out
