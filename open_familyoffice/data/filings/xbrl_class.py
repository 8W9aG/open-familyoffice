"""Read class-dimensioned XBRL facts from SEC 10-K and 10-Q instance files (#4565, #2723).

SEC EDGAR's ``companyfacts`` endpoint omits facts that carry an explicit XBRL dimension such
as ``us-gaap:StatementClassOfStockAxis``. Multi-class issuers such as Visa and Berkshire
Hathaway tag EPS and shares with that axis, so ``companyfacts`` drops them.

This module reads a filer's 10-K and 10-Q XBRL instance XMLs through EDGAR submissions. It
keeps only facts whose context carries ``StatementClassOfStockAxis`` for the requested share
class, and packs them into the dictionary shape that :func:`xbrl.series` reads.

A code of :data:`COVER_ONLY` can stand in place of a class (#2723). The module then reads only
the cover page's share count (:func:`cover_counts`).
"""

from __future__ import annotations

import functools
import json
import math
import xml.etree.ElementTree as ET
from collections.abc import Iterable, Mapping
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import spincos, spinoffs, xbrl
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get

AXIS = "StatementClassOfStockAxis"  # the XBRL dimension that names the class of common stock
LATER = "SubsequentEventTypeAxis"  # Ford's 10-Ks add it to a cover count, which it doesn't split
XBR_NS = "{http://www.xbrl.org/2003/instance}"
DIM_NS = "{http://xbrl.org/2006/xbrldi}"
COMMON_MEMBER = "CommonStockMember"  # the member of common stock with no class letter
COVER_ONLY = (xbrl.ALL_CLASSES, xbrl.COMMON)  # the codes that read only the cover's count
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
        if period is None or not xbrl.reported(period[1], filed):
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


def cover_counts(
    raw: bytes, code: str, filed: str, form: str
) -> list[tuple[str, str, str, dict[str, Any]]]:
    """The cover page's share count, over every class or of common stock only (#2723).

    With :data:`xbrl.ALL_CLASSES`, each class counts once for one date. A count with no class can
    be the total, as in Nike's filings until 2015. It can also be one more class, as in Comcast's
    of 2009. It is added to the classes unless it is their sum or repeats one of them.

    With :data:`xbrl.COMMON`, it is the count of :data:`COMMON_MEMBER`. Where a cover has no such
    member, it is the count with no class. BlackRock's covers also list a subsidiary's units, and
    the total with them.

    Args:
        raw: Raw XML bytes of the XBRL instance document.
        code: One of :data:`COVER_ONLY`.
        filed: The filing date, YYYY-MM-DD.
        form: The SEC form type, such as ``"10-K"`` or ``"10-Q"``.

    Returns:
        One ``(taxonomy, concept, unit, fact)`` tuple for each date, as :func:`parse_instance`
        gives them. A date after ``filed`` is left out.
    """
    spec = _class_concepts()["EntityCommonStockSharesOutstanding"]
    rows: list[tuple[str, str, str, dict[str, Any]]] = []
    for end, by_class in _cover_classes(raw, spec[1], filed, code).items():
        untagged = by_class.pop("", None)
        if code == xbrl.COMMON:
            total = by_class.get(COMMON_MEMBER, untagged)
        else:
            total = _total(list(by_class.values()), untagged)
        if total is not None:
            rows.append((*spec, {"end": end, "filed": filed, "form": form, "val": total}))
    return rows


def _total(classes: list[float], untagged: float | None) -> float:
    """The shares of every class, with a count that names no class (:func:`cover_counts`).

    Args:
        classes: Each class's count.
        untagged: The count with no class, or None.

    Returns:
        The classes' sum, with ``untagged`` added when it is one more class.
    """
    total = sum(classes)
    if untagged is None or untagged in classes or math.isclose(untagged, total, rel_tol=0.01):
        return total
    return total + untagged


def _cover_classes(raw: bytes, concept: str, filed: str, code: str) -> dict[str, dict[str, float]]:
    """The cover page's share count by date and class.

    Args:
        raw: Raw XML bytes of the XBRL instance document.
        concept: The count's local XBRL name.
        code: Whether to require all classes or read common stock alone.
        filed: The filing date, YYYY-MM-DD.

    Returns:
        Each date's count by the class's local member name, or "" for a count with no class. A
        breakdown by another axis, such as a subsidiary's count, is left out.
    """
    root = ET.fromstring(raw)  # noqa: S314 (the read has a cap, and expat limits entities)
    contexts: dict[str, tuple[str, str]] = {}  # each context's class and date
    for ctx in root.findall(f"{XBR_NS}context"):
        members = {
            m.attrib.get("dimension", "").rpartition(":")[2]: (m.text or "").strip()
            for m in ctx.findall(f".//{DIM_NS}explicitMember")
        }
        members.pop(LATER, None)
        if not members.keys() - {AXIS}:
            name = members.get(AXIS, "").rpartition(":")[2]
            instant = ctx.findtext(f"{XBR_NS}period/{XBR_NS}instant", default="").strip()
            contexts[ctx.attrib["id"]] = (name, instant)
    incomplete: set[str] = set()
    counts: dict[str, dict[str, float]] = {}
    for el in root:
        local = el.tag.rpartition("}")[2]  # pragma: no mutate, equivalent: Clark tag has one }
        if local != concept:
            continue
        name, end = contexts.get(el.attrib.get("contextRef", ""), ("", ""))
        try:
            value = float((el.text or "").strip())
        except ValueError:
            value = math.nan
        if not math.isfinite(value):
            incomplete.add(end)
        elif xbrl.reported(end, filed):
            counts.setdefault(end, {})[name] = value
    if code != xbrl.COMMON:
        for end in incomplete:
            counts.pop(end, None)
    return counts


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
        share_class: The share class code, such as ``"A"`` or ``"B"``, or one of
            :data:`COVER_ONLY`.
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
            rows = (
                cover_counts(raw, share_class, filed, form)
                if share_class in COVER_ONLY
                else parse_instance(raw, share_class, filed, form)
            )
            for tax, concept, unit, row in rows:
                bucket = facts.setdefault(tax, {}).setdefault(concept, {}).setdefault("units", {})
                bucket.setdefault(unit, []).append(row)
    return {"facts": facts}
