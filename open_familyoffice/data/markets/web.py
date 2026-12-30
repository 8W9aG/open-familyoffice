"""The rules for every pull's HTTP requests: same-host https redirects, and no key in a status.

Importing this module installs :class:`SameHostRedirects` as the process's urllib opener,
so ``urllib.request.urlopen`` in ``fetchers`` and ``fred`` follows its rules (#465).
"""

from __future__ import annotations

import gzip
import io
import os
import re
import ssl
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from collections.abc import Iterator, Mapping
from typing import Any

import certifi

# The environment variables that hold a provider's key, which never goes in a status. FRED and
# Alpha Vantage take theirs in the query string, and DeepSeek takes its own in a header.
KEYS = ("FRED_API_KEY", "ALPHA_VANTAGE_API_KEY", "DEEPSEEK_API_KEY", "ODDS_API_KEY")
# The most bytes that one reply may have. SEC's company facts for the largest filers are the
# biggest replies the fetchers get, at tens of megabytes.
MAX_BYTES = 128 * 1024 * 1024
MAX_NOTE = 200  # the most characters of a provider's note that a status quotes
MAX_PAGES = 1_000  # the most pages that one paged pull may request
CHUNK = 65_536  # chunk size for bounded archive reads
ZIP_CODECS = (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)  # codecs that honor chunked reads
# The project's public repository: the contact that a provider's User-Agent policy asks for.
# It is the Repository URL in pyproject.toml, which tests/test_wikipedia.py checks.
REPOSITORY = "https://github.com/8W9aG/open-familyoffice"
# The User-Agent of every fetcher that needs no other. It names the project and its public
# repository, with no personal detail. EIA's site answers 403 to the bare name (#3691).
AGENT = f"open-familyoffice ({REPOSITORY})"
# One well-formed e-mail address: one "@", with a dot in the domain. www.sec.gov answers 403 to
# an agent whose contact is malformed, such as "a@@b.org", and data.sec.gov doesn't (#2603).
CONTACT = re.compile(r"[^\s@]+@[^\s@]+\.[^\s@]+")


def contact(agent: str) -> str:
    """Check that a User-Agent holds one well-formed e-mail address as a word (#2603).

    Args:
        agent: The value of SEC_USER_AGENT.

    Returns:
        ``agent``, unchanged.

    Raises:
        ValueError: No word of ``agent`` is a well-formed address (:data:`CONTACT`). The
            message doesn't give the value: it is a contact, and the pull log is public.
    """
    if not any(CONTACT.fullmatch(word) for word in agent.split()):
        raise ValueError("SEC_USER_AGENT has no well-formed e-mail address, so www.sec.gov "
                         "answers 403: set it to '<name> <address>' (#2603)")  # fmt: skip
    return agent


def read(response: Any, what: str, cap: int | None = None) -> bytes:
    """A reply's body, refused if it is larger than ``cap`` or was cut short.

    A provider's reply is untrusted input, so a pull reads at most ``cap`` + 1 bytes. Python
    gives no error when a connection ends before the reply's stated length (#4206). A price
    cut from 2345.67 to 23 would then be recorded.

    Args:
        response: The open reply, from ``urllib.request.urlopen``.
        what: What the reply is, for the error.
        cap: The most bytes it may have. None means :data:`MAX_BYTES`.

    Returns:
        The body.

    Raises:
        ValueError: The body is larger than ``cap``, or shorter than its ``Content-Length``.
    """
    cap = MAX_BYTES if cap is None else cap
    data: bytes = response.read(cap + 1)
    if len(data) > cap:
        raise ValueError(f"{what}: the reply is over {cap} bytes")
    if missing := getattr(response, "length", None):  # the stated bytes that never came
        raise ValueError(f"{what}: the reply was cut short, {missing} bytes are missing")
    return data


def read_bounded(stream: Any, what: str, cap: int) -> bytes:
    """Read a binary stream in fixed chunks, refusing payloads over ``cap`` bytes.

    Args:
        stream: A readable binary stream, such as a ``ZipExtFile`` or ``GzipFile``.
        what: What the stream is, for the error message.
        cap: The maximum number of bytes allowed.

    Returns:
        The decompressed bytes.

    Raises:
        ValueError: The stream yields more than ``cap`` bytes.
    """
    parts: list[bytes] = []
    total = 0
    while True:
        chunk = stream.read(min(CHUNK, cap + 1 - total))
        if not chunk:
            return b"".join(parts)
        total += len(chunk)
        if total > cap:
            raise ValueError(f"{what} is over {cap} bytes")
        parts.append(chunk)


def read_lines(stream: Any, what: str, cap: int) -> Iterator[bytes]:
    """Yield lines from a binary stream in bounded chunks, refusing streams over ``cap`` bytes.

    Args:
        stream: A readable binary stream.
        what: What the stream is, for the error message.
        cap: The maximum cumulative bytes allowed across the whole stream.

    Yields:
        Each line as raw bytes.

    Raises:
        ValueError: The stream yields more than ``cap`` bytes.
    """
    buf = b""
    total = 0
    while True:
        chunk = stream.read(min(CHUNK, cap + 1 - total))
        if not chunk:
            if buf:
                yield buf
            return
        total += len(chunk)
        if total > cap:
            raise ValueError(f"{what} exceeds {cap} bytes")
        buf += chunk
        while b"\n" in buf:
            line, buf = buf.split(b"\n", 1)
            yield line + b"\n"


def check_zip_member(info: zipfile.ZipInfo, what: str) -> None:
    """Refuse ZIP compression methods that bypass bounded chunk reads.

    Args:
        info: The ZIP member metadata.
        what: What the member is, for the error message.

    Raises:
        ValueError: The member uses an unsupported compression method.
    """
    if info.compress_type not in ZIP_CODECS:
        raise ValueError(f"{what}: unsupported zip compression {info.compress_type}")


def unzip(archive: zipfile.ZipFile, member: str | zipfile.ZipInfo, what: str, cap: int) -> bytes:
    """Extract one ZIP member with codec validation and a strict decompressed byte cap.

    Args:
        archive: The open ZIP archive.
        member: The member name or :class:`zipfile.ZipInfo`.
        what: What the member is, for the error message.
        cap: The maximum decompressed bytes allowed.

    Returns:
        The decompressed member bytes.
    """
    info = archive.getinfo(member) if isinstance(member, str) else member
    check_zip_member(info, what)
    with archive.open(info) as raw:
        return read_bounded(raw, what, cap)


def gunzip(raw: bytes, what: str, cap: int) -> bytes:
    """Decompress a gzip payload with a strict output byte cap.

    Args:
        raw: The compressed gzip bytes.
        what: What the payload is, for the error message.
        cap: The maximum decompressed bytes allowed.

    Returns:
        The decompressed bytes.
    """
    with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
        return read_bounded(stream, what, cap)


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
    with its key. A key can be set with a space or a newline at its end, which an error shows
    in another form. So the key is looked for without them, and as a URL writes it.

    Args:
        text: Any text, such as an error's message.

    Returns:
        The text with no key in it.
    """
    for name in KEYS:
        key = os.environ.get(name, "").strip()
        if key:
            text = text.replace(key, "***").replace(urllib.parse.quote_plus(key), "***")
    return text


def note(reply: Mapping[str, Any]) -> str:
    """The text of a reply that has no data, for a status: such as a provider's rate limit.

    The keys go before the cut (#4209). A cut through a key would leave a part of it, which
    :func:`redact` doesn't find.

    Args:
        reply: The parsed reply.

    Returns:
        Its values as text, with no key, and at most :data:`MAX_NOTE` characters.
    """
    return redact(" ".join(str(v) for v in reply.values()))[:MAX_NOTE]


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


def tls_context() -> ssl.SSLContext:
    """An SSL context that trusts the system CA store and certifi's bundle (#4929).

    A machine's ``SSL_CERT_FILE`` (such as macOS's ``/etc/ssl/cert.pem``) can lack a newer
    root such as Sectigo R46. Loading certifi's bundle alongside the default store verifies
    hosts like ``www.treasurydirect.gov`` while keeping TLS verification on.

    Returns:
        An ``ssl.SSLContext`` with verification enabled and both CA stores loaded.
    """
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    return context


# Every pull's urlopen, in fetchers, fred and auctions, follows these redirect and TLS rules.
urllib.request.install_opener(
    urllib.request.build_opener(
        SameHostRedirects, urllib.request.HTTPSHandler(context=tls_context())
    )
)
