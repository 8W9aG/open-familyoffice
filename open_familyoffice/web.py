"""The rules for every pull's HTTP requests: same-host https redirects, and no key in a status.

Importing this module installs :class:`SameHostRedirects` as the process's urllib opener,
so ``urllib.request.urlopen`` in ``fetchers`` and ``fred`` follows its rules (#465).
"""

from __future__ import annotations

import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

# The environment variables whose values go in a provider's query string, never in a status.
KEYS = ("FRED_API_KEY", "ALPHA_VANTAGE_API_KEY")
# The most bytes that one reply may have. SEC's company facts for the largest filers are the
# biggest replies the fetchers get, at tens of megabytes.
MAX_BYTES = 128 * 1024 * 1024
MAX_PAGES = 1_000  # the most pages that one paged pull may request


def read(response: Any, what: str, cap: int | None = None) -> bytes:
    """A reply's body, refused if it is larger than ``cap``.

    A provider's reply is untrusted input, so a pull reads at most ``cap`` + 1 bytes.

    Args:
        response: The open reply, from ``urllib.request.urlopen``.
        what: What the reply is, for the error.
        cap: The most bytes it may have. None means :data:`MAX_BYTES`.

    Returns:
        The body.

    Raises:
        ValueError: The body is larger than ``cap``.
    """
    cap = MAX_BYTES if cap is None else cap
    data: bytes = response.read(cap + 1)
    if len(data) > cap:
        raise ValueError(f"{what}: the reply is over {cap} bytes")
    return data


def too_many_pages(what: str) -> str:
    """The message for a paged pull that has asked for :data:`MAX_PAGES` pages.

    A paged pull stops on a short page. A provider that never sends one would keep it going,
    so each pull asks for at most :data:`MAX_PAGES` pages.

    Args:
        what: What the pull is.

    Returns:
        The message, for a ``ValueError``.
    """
    return f"{what}: no short page in {MAX_PAGES} pages"


def redact(text: str) -> str:
    """The text with every API key in :data:`KEYS` replaced by "***".

    A pull's status is logged and printed, and a provider's error or note can echo the URL,
    with its key.

    Args:
        text: Any text, such as an error's message.

    Returns:
        The text with no key in it.
    """
    for name in KEYS:
        key = os.environ.get(name)
        if key:
            text = text.replace(key, "***")
    return text


class SameHostRedirects(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only to https on the same host. Two providers take a key in the URL."""

    def redirect_request(self, req: urllib.request.Request, fp: Any, code: int, msg: str,
                         headers: Any, newurl: str) -> urllib.request.Request | None:  # fmt: skip
        """Refuse a redirect to another host or to plain http, and follow any other.

        Args:
            req: The request that was redirected.
            fp: The response's body.
            code: The HTTP status.
            msg: Its reason.
            headers: The response's headers.
            newurl: Where the redirect points.

        Returns:
            The new request, as urllib makes it.

        Raises:
            urllib.error.HTTPError: The redirect leaves https or the host. Its message names
                only the scheme and the host, never the URL with its query.
        """
        old, new = urllib.parse.urlsplit(req.full_url), urllib.parse.urlsplit(newurl)
        if new.scheme != "https" or new.hostname != old.hostname:
            where = f"{new.scheme}://{new.hostname}"
            raise urllib.error.HTTPError(where, code, f"refused a redirect to {where}", headers, fp)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


# Every pull's urlopen, in fetchers and fred, follows these redirect rules.
urllib.request.install_opener(urllib.request.build_opener(SameHostRedirects))
