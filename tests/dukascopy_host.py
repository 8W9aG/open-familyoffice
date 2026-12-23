"""A stand-in for the host of Dukascopy's datafeed, for the tests that read over it (#3845)."""

import io

from open_familyoffice.data import dukascopy_line


class Reply(io.BytesIO):
    """A reply of the feed. ``length`` counts the bytes still to come, as http.client's does."""

    def __init__(self, body=b"", status=200, will_close=False, missing=0):
        super().__init__(body)
        self.status, self.reason, self.headers = status, "busy", {}
        self.will_close, self.length, self.sizes = will_close, len(body) + missing, []

    def read1(self, size=-1):
        self.sizes.append(size)
        chunk = super().read1(size)
        self.length -= len(chunk)
        return chunk


class Host:
    """The feed's host. Each request takes its next answer: a reply, or an error to raise.

    A clock that only a sleep or an answer moves gives the time.
    """

    def __init__(self, monkeypatch, *answers, took=0.0):
        self.answers, self.took, self.now = list(answers), took, 1000.0
        self.sleeps, self.timeouts, self.opened, self.requests = [], [], [], []
        monkeypatch.setattr(dukascopy_line.time, "monotonic", lambda: self.now)
        monkeypatch.setattr(dukascopy_line.time, "sleep", self.sleep)
        monkeypatch.setattr(dukascopy_line.http.client, "HTTPSConnection", self.connection)

    def sleep(self, seconds):
        self.sleeps.append(seconds)
        self.now += seconds

    def connection(self, host, timeout):
        assert host == "datafeed.dukascopy.com"
        self.opened.append(Connection(self, timeout))
        return self.opened[-1]


class Connection:
    """One connection to :class:`Host`, which must not be used before its reply is closed."""

    def __init__(self, host, timeout):
        self.host, self.timeout, self.sock = host, timeout, None
        self.closed, self.reply = False, None

    def connect(self):
        self.sock = self

    def settimeout(self, seconds):
        self.timeout = seconds

    def request(self, method, path, headers):
        assert self.sock is self and not self.closed
        assert self.reply is None or self.reply.closed
        self.host.requests.append((method, path, headers))
        self.host.timeouts.append(self.timeout)

    def getresponse(self):
        host = self.host
        host.now += min(host.took, self.timeout)
        answer = host.answers.pop(0) if len(host.answers) > 1 else host.answers[0]
        if isinstance(answer, BaseException):
            raise answer
        self.reply = answer
        return answer

    def close(self):
        self.closed = True
