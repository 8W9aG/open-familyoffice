"""Dated 10-K and 8-K Item 2.02 narrative-to-numbers readings through DeepSeek (#800, #4359).

Reads each company's dated 10-K sections (Item 1A and Item 7, #568) and point-in-time
``sec-xbrl`` base-year numbers (#589). Calls the language model with a frozen prompt and asks
for JSON in the shape of a fixed JSON Schema. Caches each immutable artifact under
``<root>/narratives/<model_id>/<prompt_version>/<CIK>/<accession>.json``.

Inputs revise only on a new 10-K filing or an 8-K Item 2.02 earnings announcement (#567).
Only numeric DCF drivers are recorded in the ``sec-narrative`` observation store, stamped at
each filing's SEC acceptance time. Reruns and CI backtest verification read those stored bars
with zero API calls.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from collections.abc import Callable, Mapping, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from labinacan.progress import Progress

from open_familyoffice.data.filings import filings, xbrl
from open_familyoffice.data.filings.narrative_prompt import (
    FORMAT_INSTRUCTION as FORMAT_INSTRUCTION,
)
from open_familyoffice.data.filings.narrative_prompt import (
    PROMPTS as PROMPTS,
)
from open_familyoffice.data.filings.narrative_prompt import (
    RESPONSE_SCHEMA as RESPONSE_SCHEMA,
)
from open_familyoffice.data.filings.narrative_prompt import (
    bar_values as bar_values,
)
from open_familyoffice.data.filings.narrative_prompt import (
    format_input as format_input,
)
from open_familyoffice.data.filings.narrative_prompt import (
    validate_stories as validate_stories,
)
from open_familyoffice.data.filings.spinoffs import FILING_URL, SUBMISSIONS_URL, Get
from open_familyoffice.data.markets import web
from open_familyoffice.rules import dcf
from open_familyoffice.storage.files import write_atomic
from open_familyoffice.store.store import Bar

DATASET = dcf.DATASET
FOLDER = "narratives"
# DeepSeek's OpenAI-format chat endpoint (api-docs.deepseek.com, #4359).
API_URL = "https://api.deepseek.com/chat/completions"
API_KEY_ENV = "DEEPSEEK_API_KEY"
DEFAULT_MODEL = "deepseek-flash"
DEFAULT_PROMPT = "v1"
# The thinking effort (``reasoning_effort``), set because the default can change. "high" is
# DeepSeek's default on 2026-12-26. Each artifact records it.
EFFORT = "high"
# The one reason to stop that gives a complete reply. DeepSeek's others (length,
# content_filter, tool_calls, insufficient_system_resource, aborted) leave no reading.
COMPLETE = "stop"
MIN_YEAR = 2020  # earliest 10-K acceptance year pulled for the initial historical sample
# The token limit for thinking and reply together. It is DeepSeek's default for thinking mode,
# so that the thinking never cuts the JSON short.
MAX_TOKENS = 65_536
TIMEOUT_SECONDS = 120
RETRY_AFTER = timedelta(days=1)  # the wait after a reply that gave no reading: each call is paid
SAFE_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
XBRL_URL = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json"

LLMCaller = Callable[[str, str, str], tuple[dict[str, Any], str]]


def symbol_for(cik: str | int, model_id: str, prompt_version: str) -> str:
    """Format a ``sec-narrative`` series symbol as ``<CIK>.<model_id>.<prompt_version>``.

    Args:
        cik: Company central index key.
        model_id: Pinned model id.
        prompt_version: Frozen prompt version.

    Returns:
        Formatted series symbol.

    Examples:
        >>> symbol_for(320193, "deepseek-flash", "v1")
        '320193.deepseek-flash.v1'
    """
    return f"{int(cik)}.{model_id}.{prompt_version}"


def parse_symbol(symbol: str) -> tuple[int, str, str]:
    """Parse ``<CIK>.<model_id>.<prompt_version>`` cleanly even when ``model_id`` has dots.

    Args:
        symbol: Series symbol.

    Returns:
        Tuple of ``(cik, model_id, prompt_version)``.

    Raises:
        ValueError: ``symbol`` does not match the required format or names an unknown prompt.

    Examples:
        >>> parse_symbol("320193.deepseek-flash.v1")
        (320193, 'deepseek-flash', 'v1')
    """
    cik_text, sep1, rest = symbol.partition(".")
    model_id, sep2, prompt_version = rest.rpartition(".")
    if not (
        sep1
        and sep2
        and cik_text.isdigit()
        and SAFE_TOKEN.fullmatch(model_id)
        and prompt_version in PROMPTS
    ):
        raise ValueError(
            f"{symbol!r} is not <CIK>.<model_id>.<prompt_version> with a known prompt version"
        )
    return int(cik_text), model_id, prompt_version


def artifact_path(root: Path, model_id: str, prompt_version: str, cik: int, accession: str) -> Path:
    """Path where one immutable LLM reading artifact is cached under ``root``.

    Args:
        root: Store root directory.
        model_id: Model identifier.
        prompt_version: Prompt template version.
        cik: Company central index key.
        accession: SEC accession number.

    Returns:
        Absolute or relative file path under ``root / FOLDER``.

    Raises:
        ValueError: ``accession`` or ``model_id`` is not safe for a path segment.
    """
    if not filings.ACCESSION.fullmatch(accession):
        raise ValueError(f"{accession!r} is not an SEC accession number")
    if not SAFE_TOKEN.fullmatch(model_id) or prompt_version not in PROMPTS:
        raise ValueError(f"invalid model/prompt: {model_id!r}, {prompt_version!r}")
    return root / FOLDER / model_id / prompt_version / str(cik) / f"{accession}.json"


def _sha256(text: str) -> str:
    """Return the hex SHA-256 digest of UTF-8 ``text``.

    Args:
        text: Input string.

    Returns:
        64-character hex digest.
    """
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def call_llm(
    system_prompt: str,
    user_content: str,
    model_id: str,
    *,
    api_key: str | None = None,
    endpoint: str = API_URL,
) -> tuple[dict[str, Any], str]:
    """Call DeepSeek's chat completions API with JSON Output for the reply (#4359).

    JSON Output makes the reply valid JSON, but the API does not enforce a schema. So the
    request sends :data:`FORMAT_INSTRUCTION` after the frozen prompt, and
    ``validate_stories`` checks each field. The request sends no temperature, because the
    API ignores it in thinking mode.

    Args:
        system_prompt: Frozen instruction prompt.
        user_content: Dated filing text and base-year XBRL summary.
        model_id: Exact API model identifier.
        api_key: API key; defaults to ``DEEPSEEK_API_KEY`` from the environment.
        endpoint: HTTPS chat completions URL.

    Returns:
        Tuple of ``(parsed_json_payload, returned_model_id)``.

    Raises:
        FetchSkipped: ``DEEPSEEK_API_KEY`` is not configured.
        ValueError: The reply stopped for a reason other than ``"stop"``, or gave no JSON
            text.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped

    key = (api_key if api_key is not None else os.environ.get(API_KEY_ENV, "")).strip()
    if not key:
        raise FetchSkipped(f"no key: set {API_KEY_ENV}")
    body = {
        "model": model_id,
        "max_tokens": MAX_TOKENS,
        "reasoning_effort": EFFORT,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "system", "content": FORMAT_INSTRUCTION},
            {"role": "user", "content": user_content},
        ],
    }
    request = urllib.request.Request(  # noqa: S310 (fixed https endpoint)
        endpoint,
        data=json.dumps(body).encode("utf-8"),  # pragma: no mutate, codec names fold case
        headers={
            "authorization": f"Bearer {key}",  # pragma: no mutate, urllib capitalizes names
            "content-type": "application/json",  # pragma: no mutate, as above
        },
    )
    with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:  # noqa: S310
        raw = web.read(response, endpoint)
    reply = json.loads(raw)
    choice = (reply.get("choices") or [{}])[0]
    stop = choice.get("finish_reason")
    if stop != COMPLETE:
        raise ValueError(f"LLM stopped with {stop!r}: no complete reading")
    content = (choice.get("message") or {}).get("content")
    # JSON Output can give blank content also when it stops normally (DeepSeek's JSON Output docs).
    if not isinstance(content, str) or not content.strip():
        raise ValueError("empty LLM completion content")
    return json.loads(content), str(reply.get("model", model_id))


def _xbrl_snapshot(document: Mapping[str, Any], as_of_day: str) -> dict[str, float]:
    """Extract the latest annual XBRL base-year values filed on or before ``as_of_day``.

    Args:
        document: Parsed SEC XBRL company-facts JSON.
        as_of_day: Filing acceptance date ``YYYY-MM-DD``.

    Returns:
        Dictionary of available base-year financial fields known as of ``as_of_day``.
    """
    snapshot: dict[str, float] = {}
    for field in dcf.XBRL_FIELDS:
        known = [
            (end, filed, val)
            for end, filed, val in xbrl.series(document, field)
            if filed <= as_of_day
        ]
        if known:
            # Prefer the newest fiscal period end, then the newest filing vintage for that period.
            known.sort(key=lambda row: (row[0], row[1]))
            snapshot[field] = float(known[-1][2])
    return snapshot


def select_filings(
    pages: Sequence[Mapping[str, list[str]]],
    since: str | None,
    *,
    min_year: int = MIN_YEAR,
) -> list[filings.Filing]:
    """Select dated 10-K filings and post-latest-10-K 8-K Item 2.02 earnings releases (#567, #568).

    Args:
        pages: EDGAR submissions pages (recent page first).
        since: Latest stored ``sec-narrative`` bar acceptance timestamp, or None.
        min_year: Earliest calendar year for historical 10-K selection when ``since`` is None.

    Returns:
        Selected filings in ascending acceptance-time order.
    """
    cutoff = datetime.fromisoformat(since) if since is not None else None
    ten_ks: list[filings.Filing] = []
    eight_ks: list[filings.Filing] = []
    # Scan recent and archive submissions pages for 10-Ks and Item 2.02 8-Ks.
    for page in pages:
        forms = page["form"]
        items_col = page.get("items", [""] * len(forms))
        for n, form in enumerate(forms):
            doc = page["primaryDocument"][n]
            if not doc:
                continue
            accepted = datetime.fromisoformat(page["acceptanceDateTime"][n]).astimezone(UTC)
            entry = filings.Filing(accepted.isoformat(), form, page["accessionNumber"][n], doc)
            if form == "10-K" and accepted.year >= min_year:
                ten_ks.append(entry)
            elif form == "8-K":
                items = {x.strip() for x in str(items_col[n]).split(",")}
                if "2.02" in items and accepted.year >= min_year:
                    eight_ks.append(entry)
    ten_ks.sort()
    latest_10k = datetime.fromisoformat(ten_ks[-1].accepted) if ten_ks else None
    selected = list(ten_ks)
    for filing in sorted(eight_ks):
        when = datetime.fromisoformat(filing.accepted)
        if (latest_10k is not None and when > latest_10k) or (cutoff is not None and when > cutoff):
            selected.append(filing)
    selected.sort()
    return [f for f in selected if cutoff is None or datetime.fromisoformat(f.accepted) > cutoff]


def _filing_parts(root: Path, cik: int, filing: filings.Filing, get: Get) -> dict[str, str]:
    """Read a 10-K from the ``filings/`` cache (through :mod:`filings`) or fetch an 8-K's text.

    Args:
        root: Store root directory.
        cik: Company central index key.
        filing: Filing metadata.
        get: SEC HTTP reader.

    Returns:
        Mapping of section names to clean text.
    """
    if filing.form == "10-K":
        return filings.read(root, cik, filing, get)
    if not filings.DOCUMENT.fullmatch(filing.document):
        raise ValueError(f"{filing.document!r} is not a filing document")
    folder = filing.accession.replace("-", "")
    raw = get(FILING_URL.format(cik=cik, folder=folder, name=filing.document))
    return {"full": filings.clean(raw)}


def _reply(
    failed: Path, accession: str, ask: Callable[[], tuple[dict[str, Any], str]]
) -> tuple[dict[str, Any], str, tuple[dcf.StoryInputs, ...]]:
    """Ask the model about one filing, at most once in :data:`RETRY_AFTER` while it fails (#4520).

    Args:
        failed: The file that holds the time of the last reply that gave no reading.
        accession: The filing's accession number, for the error.
        ask: Calls the model.

    Returns:
        The payload, the model that replied and the validated stories.

    Raises:
        ValueError: The reply gave no reading, now or less than :data:`RETRY_AFTER` ago.
    """
    if failed.is_file():
        again = datetime.fromisoformat(failed.read_text()) + RETRY_AFTER
        if datetime.now(UTC) < again:  # pragma: no mutate, equal only to the microsecond
            raise ValueError(f"{accession}: no reading, asked again from {again.isoformat()}")
    try:
        payload, returned_model = ask()
        return payload, returned_model, validate_stories(payload)
    except (ValueError, TypeError, AttributeError, KeyError) as error:  # a reply of a wrong shape
        write_atomic(failed, datetime.now(UTC).isoformat())
        raise ValueError(f"{accession}: {type(error).__name__}: {error}") from error


def read_or_call(
    root: Path,
    cik: int,
    filing: filings.Filing,
    model_id: str,
    prompt_version: str,
    parts: Mapping[str, str],
    snapshot: Mapping[str, float],
    caller: LLMCaller,
) -> tuple[dcf.StoryInputs, ...]:
    """Load a cached reading artifact or invoke ``caller`` once and persist it immutably.

    Args:
        root: Store root directory.
        cik: Company central index key.
        filing: Filing metadata.
        model_id: Pinned model identifier.
        prompt_version: Frozen prompt version key in :data:`PROMPTS`.
        parts: Extracted filing sections.
        snapshot: Point-in-time XBRL base-year numbers.
        caller: Callable ``(system_prompt, user_content, model_id) -> (payload, returned_model)``.

    Returns:
        Validated ``(bear, base, bull)`` stories.
    """
    target = artifact_path(root, model_id, prompt_version, cik, filing.accession)
    if target.is_file():
        cached = json.loads(
            target.read_text(encoding="utf-8")  # pragma: no mutate, equivalent on UTF-8 hosts
        )
        return validate_stories(cached)
    system_prompt = PROMPTS[prompt_version]
    user_content = format_input(cik, filing, parts, snapshot)
    payload, returned_model, stories = _reply(
        target.with_suffix(".failed"),
        filing.accession,
        lambda: caller(system_prompt, user_content, model_id),
    )
    # Persist full provenance (prompt text, hashes, model version, filing snapshot, stories).
    artifact = {
        "cik": cik,
        "accession": filing.accession,
        "form": filing.form,
        "accepted": filing.accepted,
        "model_requested": model_id,
        "model_returned": returned_model,
        "effort": EFFORT,
        "prompt_version": prompt_version,
        "prompt_hash": _sha256(system_prompt),
        "prompt_text": system_prompt,
        "format_hash": _sha256(FORMAT_INSTRUCTION),
        "filing_sha256": _sha256(user_content),
        "base_year": dict(snapshot),
        "stories": payload["stories"],
    }
    # Whole, so that a pull that is stopped leaves no part of a file (#3624).
    write_atomic(target, json.dumps(artifact, indent=2, sort_keys=True))
    return stories


def _submissions(cik: int, get: Get) -> list[dict[str, list[str]]]:
    """Fetch a company's recent EDGAR submissions page and any archive page overlapping MIN_YEAR.

    Args:
        cik: Company central index key.
        get: SEC HTTP reader.

    Returns:
        List of submissions column dictionaries.

    Raises:
        ValueError: An archive submissions filename fails validation.
    """
    main = json.loads(get(SUBMISSIONS_URL.format(name=f"CIK{cik:010d}.json")))
    pages: list[dict[str, list[str]]] = [main["filings"]["recent"]]
    earliest = f"{MIN_YEAR}-01-01"
    for entry in main["filings"].get("files", []):
        name = entry["name"]
        if not filings.SUBMISSION.fullmatch(name):
            raise ValueError(f"{name!r} is not a submissions file")
        filing_to = entry.get("filingTo")
        if filing_to and filing_to < earliest:
            continue
        pages.append(json.loads(get(SUBMISSIONS_URL.format(name=name))))
    return pages


def fetch(
    symbol: str,
    horizon: str,
    last: str | None,
    get: Get,
    root: Path | None = None,
    caller: LLMCaller | None = None,
) -> list[Bar]:
    """Pull point-in-time LLM narrative DCF inputs for one company (#800).

    Args:
        symbol: ``<CIK>.<model_id>.<prompt_version>``.
        horizon: Unused: filings arrive on their own schedule.
        last: Acceptance timestamp of the latest stored bar, or None for full sample backfill.
        get: SEC HTTP reader.
        root: Store root directory holding ``filings/`` and ``narratives/``.
        caller: Optional LLM caller override for testing; defaults to :func:`call_llm`.

    Returns:
        Numeric ``sec-narrative`` bars stamped at each filing's acceptance time.

    Raises:
        ValueError: ``root`` is None or ``symbol`` is invalid, or the first filing to read gave
            no reading.
        FetchSkipped: A later filing gave no reading. It holds the bars before that filing, so
            the next pull starts there.
    """
    from open_familyoffice.data.markets.fetchers import PARTIAL, FetchSkipped

    del horizon
    if root is None:
        raise ValueError("no store root: sec-narrative caches reading artifacts in the store")
    cik, model_id, prompt_version = parse_symbol(symbol)
    chosen = select_filings(_submissions(cik, get), last)
    if not chosen:
        return []
    facts = json.loads(get(XBRL_URL.format(cik=cik)))
    invoke = caller or call_llm
    progress = Progress(f"narrative readings for CIK {cik}", len(chosen))
    bars: list[Bar] = []
    # Process each selected filing in acceptance order, skipping 404 documents cleanly.
    for filing in chosen:
        progress.step()
        try:
            parts = _filing_parts(root, cik, filing, get)
        except urllib.error.HTTPError as error:
            if error.code != filings.NOT_FOUND:
                raise
            continue
        snapshot = _xbrl_snapshot(facts, filing.accepted[:10])
        try:
            stories = read_or_call(
                root, cik, filing, model_id, prompt_version, parts, snapshot, invoke
            )
        except (ValueError, OSError, FetchSkipped) as error:
            if not bars:
                raise
            raise FetchSkipped(f"{PARTIAL}{type(error).__name__}: {error}", bars) from error
        bars.append(Bar(filing.accepted, bar_values(stories, is_8k=filing.form == "8-K")))
    return bars
