"""Read class-dimensioned XBRL facts from SEC 10-K and 10-Q instance files (#4565, #2723).

SEC EDGAR's ``companyfacts`` endpoint omits facts that carry an explicit XBRL dimension such
as ``us-gaap:StatementClassOfStockAxis``. Multi-class issuers such as Visa and Berkshire
Hathaway tag EPS and shares with that axis, so ``companyfacts`` drops them.

This module reads a filer's 10-K and 10-Q XBRL instance XMLs through EDGAR submissions. It
keeps only facts whose context carries ``StatementClassOfStockAxis`` for the requested share
class, and packs them into the dictionary shape that :func:`xbrl.series` reads.
"""

from __future__ import annotations

import functools
import json
import math
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Mapping
from datetime import date
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import spincos, spinoffs, xbrl
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get

AXIS = "StatementClassOfStockAxis"  # the XBRL dimension that names the class of common stock
XBR_NS = "{http://www.xbrl.org/2003/instance}"
DIM_NS = "{http://xbrl.org/2006/xbrldi}"
SKIP_XML = ("FilingSummary.xml", "MetaLinks.xml")  # non-instance XML files in a filing folder


@functools.cache
def _class_concepts() -> dict[str, tuple[str, str, str]]:
    """Map each class-scoped concept's local name to ``(taxonomy, concept, unit)``.

    Returns:
        Mapping from local XBRL element name to ``(taxonomy, concept, unit)``.
    """
    out: dict[str, tuple[str, str, str]] = {}
    for field in xbrl.CLASS_FIELDS:
        base = xbrl.QUARTERLY.get(field, field)
        unit = "shares" if base in xbrl.SHARE_COUNTS else "USD/shares"
        for concept in xbrl.FIELDS[base][0]:
            taxonomy, _, name = concept.rpartition(":")
            out[name] = (taxonomy or "us-gaap", name, unit)
    return out


def member_matches(member: str, share_class: str) -> bool:
    """Whether an XBRL explicit member names ``share_class`` on :data:`AXIS`.

    Args:
        member: The member's QName, such as ``us-gaap:CommonClassAMember`` or
            ``brka:EquivalentClassBMember``.
        share_class: The share class code, such as ``"A"`` or ``"B"``.

    Returns:
        True when the member's local name is ``CommonClass<share_class>Member`` or
        ``EquivalentClass<share_class>Member``.
    """
    local = member.rpartition(":")[2]
    return local in (f"CommonClass{share_class}Member", f"EquivalentClass{share_class}Member")


def instance_name(names: Iterable[str]) -> str | None:
    """The XBRL instance XML file in a filing folder's listing, or None.

    Prefers the inline-XBRL extracted instance (``*_htm.xml``), then falls back to a legacy
    instance XML (excluding linkbases, summary, metadata and ``R*.xml`` report fragments).

    Args:
        names: File names in the filing's ``index.json`` directory listing.

    Returns:
        The instance file name, or None when the folder holds no instance XML.
    """
    files = list(names)
    for name in files:
        if name.endswith("_htm.xml"):
            return name
    for name in spincos.instances(files):
        if name not in SKIP_XML and not (name.startswith("R") and name[1:-4].isdigit()):
            return name
    return None


def filings(pages: Iterable[Mapping[str, Any]], since: str = "") -> list[tuple[str, str, str]]:
    """Every 10-K and 10-Q with XBRL in EDGAR submissions pages, on or after ``since``.

    Args:
        pages: The ``recent`` and archive submission pages for one CIK.
        since: The earliest filing date (YYYY-MM-DD) to include, or ``""`` for all.

    Returns:
        ``(filing_date, form, accession_number)`` sorted by filing date and accession number.
    """
    found: list[tuple[str, str, str]] = []
    for page in pages:
        for i, form in enumerate(page["form"]):
            filed = page["filingDate"][i]
            if form in spincos.PERIODIC and page["isXBRL"][i] and filed >= since:
                found.append((filed, form, page["accessionNumber"][i]))
    return sorted(found)


def _matching_contexts(root: ET.Element, share_class: str) -> dict[str, tuple[str, str]]:
    """Contexts whose only explicit dimension is :data:`AXIS` matching ``share_class``.

    Args:
        root: Parsed root element of an XBRL instance XML.
        share_class: The share class code, such as ``"A"`` or ``"B"``.

    Returns:
        Mapping from context id to ``(start, end)`` where ``start`` is ``""`` for an instant.
    """
    matched: dict[str, tuple[str, str]] = {}
    for ctx in root.findall(f"{XBR_NS}context"):
        members = ctx.findall(f".//{DIM_NS}explicitMember")
        if len(members) != 1:
            continue  # skip undimensioned contexts and multi-axis breakdowns
        dim = members[0].attrib.get("dimension", "").rpartition(":")[2]
        text = (members[0].text or "").strip()  # pragma: no mutate, equivalent: no member is XXXX
        if dim != AXIS or not member_matches(text, share_class):
            continue
        period = ctx.find(f"{XBR_NS}period")
        if period is None:
            continue
        instant = period.findtext(f"{XBR_NS}instant", default="").strip()
        start = period.findtext(f"{XBR_NS}startDate", default="").strip()
        end = period.findtext(f"{XBR_NS}endDate", default="").strip()
        if instant:
            matched[ctx.attrib["id"]] = ("", instant)
        elif start and end:
            matched[ctx.attrib["id"]] = (start, end)
    return matched


def _reported(end: str, filed: str) -> bool:
    """Whether a period had ended when its filing came (#4800).

    A filer can write a wrong year. The next pull reads the filings since the newest bar, so a bar
    in the future would hide every later filing.

    Args:
        end: The period's end, as the filing writes it.
        filed: The filing date, YYYY-MM-DD.

    Returns:
        False for a day after ``filed``, or for a text that isn't a date.
    """
    try:
        day = date.fromisoformat(end[:10]).isoformat()
    except ValueError:
        return False
    return day == end[:10] and day <= filed  # Python also reads a date with no hyphens


def parse_instance(
    raw: bytes, share_class: str, filed: str, form: str
) -> list[tuple[str, str, str, dict[str, Any]]]:
    """Extract class-dimensioned facts from one XBRL instance XML.

    Args:
        raw: Raw XML bytes of the XBRL instance document.
        share_class: The share class code, such as ``"A"`` or ``"B"``.
        filed: The filing date, YYYY-MM-DD.
        form: The SEC form type, such as ``"10-K"`` or ``"10-Q"``.

    Returns:
        ``(taxonomy, concept, unit, fact)`` tuples ready to pack into a ``companyfacts`` dict. A
        fact whose period ends after ``filed`` is left out.
    """
    root = ET.fromstring(raw)  # noqa: S314 (the read has a cap, and expat limits entities)
    contexts = _matching_contexts(root, share_class)
    if not contexts:
        return []
    rows: list[tuple[str, str, str, dict[str, Any]]] = []
    concepts = _class_concepts()
    # Scan top-level fact elements; nested elements are contexts, units or footnotes.
    for el in root:
        local = el.tag.rpartition("}")[2]  # pragma: no mutate, equivalent: Clark tag has one }
        spec = concepts.get(local)
        if spec is None:
            continue
        ref = el.attrib.get("contextRef", "")  # pragma: no mutate, equivalent: no id is empty
        period = contexts.get(ref)
        if period is None or not _reported(period[1], filed):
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
        rows.append((*spec, fact))
    return rows


def _pages(cik: int, get: Get) -> list[dict[str, Any]]:
    """Every EDGAR submissions page for ``cik``, recent first.

    Args:
        cik: The filer's CIK.
        get: Reads one URL from the SEC.

    Returns:
        The ``recent`` block followed by any archive pages.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages = [main["filings"]["recent"]]
    pages += [
        json.loads(
            get(
                SUBMISSIONS_URL.format(
                    name=spinoffs.check_name(f["name"], spinoffs.SUBMISSION, "submissions")
                )
            )
        )
        for f in main["filings"].get("files", [])
    ]
    return pages


_cache: dict[tuple[int, str, str], dict[str, Any]] = {}  # cached class-scoped documents (#4565)


def clear_cache() -> None:
    """Drop the cached class-scoped XBRL document, so the next tick or test fetches afresh."""
    _cache.clear()


def cached_document(cik: int, share_class: str, get: Get, last: str | None, since: str) -> Any:
    """Fetch and cache class-dimensioned XBRL facts, limiting incremental pulls to ``last``.

    Args:
        cik: The filer's CIK.
        share_class: The share class code, such as ``"A"`` or ``"B"``.
        get: Reads one URL from the SEC.
        last: The newest stored bar's time, or None on a first pull.
        since: The earliest filing date (YYYY-MM-DD) to read, or ``""``.

    Returns:
        A ``companyfacts``-shaped dictionary for :func:`xbrl.series`.
    """
    filing_since = max(since, last[:10]) if last else since
    key = (cik, share_class, filing_since)
    if key not in _cache:
        doc = document(cik, share_class, spinoffs.paced(get), filing_since)
        _cache.clear()
        _cache[key] = doc
    return _cache[key]


def document(cik: int, share_class: str, get: Get, since: str = "") -> dict[str, Any]:
    """Build a ``companyfacts``-shaped document of one share class's facts from EDGAR XMLs.

    Args:
        cik: The filer's CIK.
        share_class: The share class code, such as ``"A"`` or ``"B"``.
        get: Reads one URL from the SEC (paced for SEC's rate limit).
        since: The earliest filing date (YYYY-MM-DD) to read, or ``""`` for all filings.

    Returns:
        A dictionary with ``{"facts": {taxonomy: {concept: {"units": {unit: [...]}}}}}``.
    """
    facts: dict[str, dict[str, dict[str, dict[str, list[dict[str, Any]]]]]] = {}
    targets = filings(_pages(cik, get), since)
    # Report progress because an initial full-history pull reads ~70 filings (#1120).
    progress = Progress(f"sec-xbrl {cik}:{share_class}", len(targets))
    for filed, form, accession in targets:
        progress.step()
        folder = spinoffs.check_name(accession, spinoffs.ACCESSION, "accession").replace("-", "")
        listing = json.loads(get(FILING_URL.format(cik=cik, folder=folder, name="index.json")))
        name = instance_name(item["name"] for item in listing["directory"]["item"])
        if name is not None:
            spinoffs.check_name(name, spinoffs.DOCUMENT, "document")
            raw = get(FILING_URL.format(cik=cik, folder=folder, name=name))
            for tax, concept, unit, row in parse_instance(raw, share_class, filed, form):
                bucket = facts.setdefault(tax, {}).setdefault(concept, {}).setdefault("units", {})
                bucket.setdefault(unit, []).append(row)
    return {"facts": facts}
