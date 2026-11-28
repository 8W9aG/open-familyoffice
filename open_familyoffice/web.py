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
