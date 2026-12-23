"""The one connection over which Dukascopy's files are read (#3845).

The feed (:mod:`open_familyoffice.data.dukascopy`) is slow to accept a connection, not to give a
file. So :func:`get` reads every file over one kept-alive connection (:class:`Line`), and tries a
file again when the feed fails or is slow.
"""

from __future__ import annotations

import http.client
import math
import time
import urllib.error

from open_familyoffice.data.markets import web

DATASET = "dukascopy"  # the dataset's id in the registry
HOST = "datafeed.dukascopy.com"
FOLDER = "/datafeed/"  # the folder of every file on the host
MAX_BYTES = 8_000_000  # the most that a file may hold when unpacked: an hour's ticks are less
RETRIES = 8  # the retries of a request that fails or times out
WAIT = 10.0  # the first pause before a retry, in seconds; each later pause is longer
TIMEOUT = 60.0  # the most seconds that one request waits
IDLE = 60.0  # the seconds with no use after which a connection is opened anew
FAILURES = (OSError, http.client.HTTPException)  # how a request fails, a timeout included


class Line:
    """One kept-alive connection to the datafeed, opened when a file needs it (#3845).

    A request that fails or is cut off, such as by the tick's time limit, closes the
    connection. So the rest of an old reply is never read as the next file.
    """

    def __init__(self) -> None:
        """Start with no connection."""
        self.connection: http.client.HTTPSConnection | None = None
        self.used = 0.0  # when the last file ended, on time.monotonic's clock

    def close(self) -> None:
        """Close the connection, if one is open. The next file opens a new one."""
        if self.connection is not None:
            self.connection.close()
        self.connection = None

    def ready(self) -> bool:
        """Whether a connection is open that the feed may still hold open.

        Returns:
            True when the last file ended less than :data:`IDLE` seconds ago.
        """
        return self.connection is not None and time.monotonic() - self.used < IDLE

    def read(self, path: str, deadline: float) -> bytes | None:
        """Read one file, with no second try.

        Args:
            path: The file's path under :data:`FOLDER`.
            deadline: The time on ``time.monotonic``'s clock when the pull must end.

        Returns:
            The file's packed bytes, at most one over :data:`MAX_BYTES`, or None when the feed
            has no such file (404).

        Raises:
            urllib.error.HTTPError: The feed answered with another status than 200 or 404.
        """
        if not self.ready():
            self.close()
        kept = False
        try:
            wait = min(TIMEOUT, deadline - time.monotonic())
            if self.connection is None:
                self.connection = http.client.HTTPSConnection(HOST, timeout=wait)
                self.connection.connect()
            else:
                self.connection.sock.settimeout(wait)
            # A header's name has no case, so a mutant of the case is equivalent.
            agent = {"User-Agent": web.AGENT}  # pragma: no mutate
            self.connection.request("GET", FOLDER + path, headers=agent)
            response = self.connection.getresponse()
            if response.status not in (200, 404):
                url = f"https://{HOST}{FOLDER}{path}"
                raise urllib.error.HTTPError(
                    url, response.status, response.reason, response.headers, None
                )
            body = _body(response, path, deadline)
            # Only a reply that was read to its end leaves the connection free for the next.
            kept = len(body) <= MAX_BYTES and not response.will_close
            response.close()  # Python 3.12.0 leaves a reply open that read1 read to its end
            self.used = time.monotonic()
            return body if response.status == 200 else None
        finally:
            if not kept:
                self.close()


LINE = Line()  # the process's one connection, which the seven pairs share


def get(path: str, deadline: float = math.inf, line: Line = LINE) -> bytes | None:
    """One file of the datafeed, tried again when the feed fails or is slow.

    A request that fails :data:`RETRIES` + 1 times raises its last error, one of
    :data:`FAILURES`. So does one that fails when its next try would start after the deadline.
    The feed can close a connection between two files. So a request that fails on a kept
    connection is tried again at once, on a new one.

    Args:
        path: The file's path under :data:`FOLDER`.
        deadline: The time on ``time.monotonic``'s clock when the pull must end. By
            default there is none.
        line: The connection to read over.

    Returns:
        The file's packed bytes, or None when the feed has no such file (404).

    Raises:
        TimeoutError: The deadline is past before the first try.
    """
    if time.monotonic() >= deadline:
        raise TimeoutError(f"{DATASET}: no time left to read {path}")
    for attempt in range(RETRIES + 1):  # pragma: no mutate, equivalent: the last one raises
        kept = line.ready()
        try:
            return line.read(path, deadline)
        except FAILURES as error:
            dropped = kept and not isinstance(error, urllib.error.HTTPError)
            pause = 0.0 if dropped else WAIT * (attempt + 1)
            if attempt == RETRIES or time.monotonic() + pause >= deadline:
                raise
        time.sleep(pause)
    return None  # pragma: no cover, the last attempt returns or raises


def _body(response: http.client.HTTPResponse, path: str, deadline: float) -> bytes:
    """A reply's body, at most one byte over :data:`MAX_BYTES`, read before the deadline.

    ``read1`` returns after one read of the connection, so the time is checked between reads.
    ``read`` would wait for all the bytes, and the request's timeout limits only one wait.

    Args:
        response: The open reply.
        path: The file's path, for the error.
        deadline: The time on ``time.monotonic``'s clock when the pull must end.

    Returns:
        The bytes.

    Raises:
        TimeoutError: The deadline passed before the body ended.
        ConnectionResetError: The connection ended before the body did.
    """
    body = b""
    while chunk := response.read1(min(web.CHUNK, MAX_BYTES + 1 - len(body))):
        body += chunk
        if time.monotonic() >= deadline:
            raise TimeoutError(f"{DATASET}: no time left to read {path}")
    if response.length and len(body) <= MAX_BYTES:  # read1 doesn't report a cut body
        raise ConnectionResetError(f"{DATASET}: {path} ended {response.length} bytes early")
    return body
