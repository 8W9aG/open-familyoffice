"""Supplement SEC company facts with newer 10-K and 10-Q instance files (#5089).

SEC EDGAR's ``companyfacts`` endpoint can fall behind a filer's newest 10-K and 10-Q filings.
Its ``us-gaap`` and ``dei`` facts then stay months old while ``ffd`` keeps updating. When
``submissions`` lists newer XBRL 10-K or 10-Q filings, this module reads only those XML files.
It extracts their undimensioned facts and appends them to the document.
"""

from __future__ import annotations

import functools
import json
import math
import xml.etree.ElementTree as ET
from collections.abc import Mapping
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import gross_profit, spincos, spinoffs, xbrl, xbrl_class
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get
from open_familyoffice.data.filings.xbrl_class import DIM_NS, XBR_NS
from open_familyoffice.data.filings.xbrl_fields import SUM

TAXONOMIES = ("us-gaap", "dei")  # taxonomies checked for periodic freshness


@functools.cache
def _concepts() -> dict[str, str]:
    """Map each local concept name that ``sec-xbrl`` reads to its taxonomy.

    Returns:
        Mapping from local XBRL element name to ``"us-gaap"`` or ``"dei"``.
    """
    out = dict.fromkeys(gross_profit._concepts(), "us-gaap")
    for concepts, _ in xbrl.FIELDS.values():
        for concept in concepts:
            for part in concept.split(SUM):
                taxonomy, _, local = part.rpartition(":")
                out[local] = taxonomy or "us-gaap"
    return out


def newest_periodic(document: Mapping[str, Any]) -> str:
    """The newest filing date of a 10-K or 10-Q fact in ``companyfacts``.

    Only :data:`TAXONOMIES` count, so fee-table updates in ``ffd`` do not hide stale
    financial statements.

    Args:
        document: Parsed ``companyfacts`` JSON dictionary.

    Returns:
        The newest filing date (YYYY-MM-DD), or ``""`` when no periodic fact is present.
    """
    facts = document.get("facts", {})
    return max(
        (
            fact.get("filed", "")
            for taxonomy in TAXONOMIES
            for concept in facts.get(taxonomy, {}).values()
            for items in concept.get("units", {}).values()
            for fact in items
            if fact.get("form") in spincos.PERIODIC
        ),
        default="",
    )


def _plain_contexts(root: ET.Element) -> dict[str, tuple[str, str]]:
    """Contexts that carry no XBRL dimension, matching ``companyfacts`` scope.

    Args:
        root: Parsed root element of an XBRL instance XML.

    Returns:
        Mapping from context id to ``(start, end)`` where ``start`` is ``""`` for an instant.
    """
    contexts: dict[str, tuple[str, str]] = {}
    for ctx in root.findall(f"{XBR_NS}context"):
        if (
            ctx.find(f".//{DIM_NS}explicitMember") is not None
            or ctx.find(f".//{DIM_NS}typedMember") is not None
        ):
            continue
        period = ctx.find(f"{XBR_NS}period")
        if period is None:
            continue
        instant = period.findtext(f"{XBR_NS}instant", default="").strip()
        start = period.findtext(f"{XBR_NS}startDate", default="").strip()
        end = period.findtext(f"{XBR_NS}endDate", default="").strip()
        if instant:
            contexts[ctx.attrib["id"]] = ("", instant)
        elif start and end:
            contexts[ctx.attrib["id"]] = (start, end)
    return contexts


def _measures(parent: ET.Element, path: str) -> str:
    """Join local measure names under ``path`` with ``/``.

    Args:
        parent: Element containing the measure nodes.
        path: ElementTree path to the ``measure`` children.

    Returns:
        Slash-joined local measure names, or ``""`` when none have text.
    """
    return "/".join(m.text.strip().rpartition(":")[2] for m in parent.findall(path) if m.text)


def _units(root: ET.Element) -> dict[str, str]:
    """Map each XBRL unit id to a ``companyfacts`` unit name such as ``USD`` or ``USD/shares``.

    Args:
        root: Parsed root element of an XBRL instance XML.

    Returns:
        Mapping from unit id to normalized unit string.
    """
    units: dict[str, str] = {}
    for unit in root.findall(f"{XBR_NS}unit"):
        uid = unit.attrib["id"]
        div = unit.find(f"{XBR_NS}divide")
        if div is not None:
            num = _measures(div, f"{XBR_NS}unitNumerator/{XBR_NS}measure")
            den = _measures(div, f"{XBR_NS}unitDenominator/{XBR_NS}measure")
            units[uid] = f"{num}/{den}"
        else:
            measure = _measures(unit, f"{XBR_NS}measure")
            if measure:
                units[uid] = measure
    return units


def parse_instance(raw: bytes, filed: str, form: str) -> list[tuple[str, str, str, dict[str, Any]]]:
    """Extract undimensioned facts that ``sec-xbrl`` reads from one XBRL instance XML.

    Args:
        raw: Raw XML bytes of the XBRL instance document.
        filed: The filing date, YYYY-MM-DD.
        form: The SEC form type, such as ``"10-K"`` or ``"10-Q"``.

    Returns:
        ``(taxonomy, concept, unit, fact)`` tuples ready to append to ``companyfacts``.
    """
    root = ET.fromstring(raw)  # noqa: S314 (the read has a cap, and expat limits entities)
    contexts = _plain_contexts(root)
    if not contexts:
        return []
    units = _units(root)
    concepts = _concepts()
    rows: list[tuple[str, str, str, dict[str, Any]]] = []
    for el in root:
        ns, _, local = el.tag.partition("}")  # pragma: no mutate, equivalent: Clark tag has one }
        taxonomy = concepts.get(local)
        if taxonomy is None or f"/{taxonomy}/" not in ns:
            continue
        period = contexts.get(
            el.attrib.get("contextRef", "")  # pragma: no mutate, equivalent: no id is empty
        )
        unit = units.get(
            el.attrib.get("unitRef", "")  # pragma: no mutate, equivalent: no id is empty
        )
        if period is None or unit not in xbrl.UNITS or not xbrl.reported(period[1], filed):
            continue
        try:
            value = float((el.text or "").strip())  # pragma: no mutate, equivalent: both ValueError
        except ValueError:
            continue
        if not math.isfinite(value):
            continue
        fact: dict[str, Any] = {"end": period[1], "filed": filed, "form": form, "val": value}
        if period[0]:
            fact["start"] = period[0]
        rows.append((taxonomy, local, unit, fact))
    return rows


def supplement(cik: int, document: dict[str, Any], get: Get) -> int:
    """Append facts from any XBRL 10-K or 10-Q newer than ``document``'s last periodic fact.

    Args:
        cik: The filer's CIK.
        document: Parsed ``companyfacts`` JSON dictionary, updated in place.
        get: Reads one URL from the SEC (paced for SEC's rate limit).

    Returns:
        The number of missing filings read.
    """
    newest = newest_periodic(document)
    if not newest:
        return 0
    submissions = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    missing = [
        filing
        for filing in xbrl_class.filings([submissions["filings"]["recent"]])
        if filing[0] > newest
    ]
    if not missing:
        return 0
    facts = document["facts"]
    # Report progress because a filer that fell several quarters behind reads multiple XMLs (#1120).
    progress = Progress(f"sec-xbrl {cik}", len(missing))
    for filed, form, accession in missing:
        progress.step()
        folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession").replace("-", "")
        listing = json.loads(get(FILING_URL.format(cik=cik, folder=folder, name="index.json")))
        name = xbrl_class.instance_name(item["name"] for item in listing["directory"]["item"])
        if name is None:
            continue
        spinoffs.check_name(name, spinoffs.DOCUMENT, "document")
        raw = get(FILING_URL.format(cik=cik, folder=folder, name=name))
        for taxonomy, concept, unit, row in parse_instance(raw, filed, form):
            bucket = facts.setdefault(taxonomy, {}).setdefault(concept, {}).setdefault("units", {})
            bucket.setdefault(unit, []).append(row)
    return len(missing)


def cached_facts(
    cik: int, url_template: str, get: Get, cache: dict[int, dict[str, Any]]
) -> dict[str, Any]:
    """Fetch, supplement and cache a filer's ``companyfacts`` document (#5089).

    Args:
        cik: The filer's CIK.
        url_template: Format string with ``{cik}`` for ``companyfacts``.
        get: Reads one URL from the SEC.
        cache: Single-entry cache keyed by CIK, cleared on a new CIK.

    Returns:
        The ``companyfacts`` dictionary with any newer 10-K/10-Q facts appended.
    """
    if cik not in cache:
        doc: dict[str, Any] = json.loads(get(url_template.format(cik=cik)))
        supplement(cik, doc, spinoffs.paced(get))
        cache.clear()
        cache[cik] = doc
    return cache[cik]
