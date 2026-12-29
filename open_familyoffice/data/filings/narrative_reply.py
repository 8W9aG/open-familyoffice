"""One paid question to the model about one filing, at most once a day while it fails (#4520)."""

from __future__ import annotations

import urllib.error
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.data.filings.narrative_prompt import validate_stories
from open_familyoffice.rules import dcf
from open_familyoffice.storage.files import write_atomic

RETRY_AFTER = timedelta(days=1)  # the wait after a call that gave no reading: each call is paid


def ask_once(
    failed: Path, accession: str, ask: Callable[[], tuple[dict[str, Any], str]]
) -> tuple[dict[str, Any], str, tuple[dcf.StoryInputs, ...]]:
    """Ask the model about one filing, at most once in :data:`RETRY_AFTER` while it fails.

    The time is written before the call. So a call that times out, or that the tick's time limit
    stops, waits too: the model can have worked on it (#4805). The caller removes the file once
    it has kept the reading.

    Args:
        failed: The file that holds the time of the last call that gave no reading.
        accession: The filing's accession number, for the error.
        ask: Calls the model.

    Returns:
        The payload, the model that replied and the validated stories.

    Raises:
        ValueError: The reply gave no reading, or a call less than :data:`RETRY_AFTER` ago did.
        URLError: The request was refused or not sent. The next pull asks again.
        FetchSkipped: There is no key. The next pull asks again.
    """
    from open_familyoffice.data.markets.fetchers import FetchSkipped  # it imports narrative

    if failed.is_file():
        again = datetime.fromisoformat(failed.read_text()) + RETRY_AFTER
        if datetime.now(UTC) < again:  # pragma: no mutate, equal only to the microsecond
            raise ValueError(f"{accession}: no reading, asked again from {again.isoformat()}")
    write_atomic(failed, datetime.now(UTC).isoformat())
    try:
        payload, returned_model = ask()
        return payload, returned_model, validate_stories(payload)
    except (urllib.error.URLError, FetchSkipped):  # urllib gives a plain OSError after the request
        failed.unlink()
        raise
    except (ValueError, TypeError, AttributeError, KeyError) as error:  # a reply of a wrong shape
        raise ValueError(f"{accession}: {type(error).__name__}: {error}") from error
