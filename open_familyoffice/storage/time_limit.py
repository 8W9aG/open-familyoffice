"""A limit on the time that a hanging or failing source can take from one tick (#3624).

The hourly tick pulls the live units' series before any unit acts. So a source that hangs would
delay every unit. :class:`SourceLimit` stops a fetch at its limit, and the tick goes on.

**What a stopped fetch may write.** A timer signal raises inside the fetch itself, so no thread
is left that could write later. What the fetch recorded before the stop stays, such as the
markets of a prediction-market series, and the next pull goes on from there. The store writes
its lines under :func:`held`, so a stop never cuts a line.
"""

from __future__ import annotations

import functools
import signal
import time
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import ParamSpec, TypeVar

P = ParamSpec("P")
T = TypeVar("T")

# The seconds that a source may use in one tick, also when each fetch passes (#4805). The most that
# one used was about 950 s, in the 26 hours to 2026-12-29. A tick may take 7,200 s.
TOTAL = 2700.0
LIMIT = 900.0  # seconds; the longest pull that passed on Modal took 463 s (2026-12-22)
# A dataset that reads a site for each family of its symbols, such as "ecb" of "ecb.rate". Each
# family has its own time, so one bank's hanging site can't use up another's (#4522).
BY_FAMILY = frozenset({"macro-calendar"})
AGAIN = 5.0  # the seconds between two tries to stop a fetch that swallowed the first one

_holds = 0  # how many blocks of :func:`held` are open


class SourceHung(TimeoutError):  # noqa: N818 (the name goes in the pull's status)
    """A source has used up its time in this tick."""


class _Stop(BaseException):
    """Raised in the fetch by the timer. No ``except Exception`` of a fetcher can catch it."""


@contextmanager
def held() -> Iterator[None]:
    """Hold back a stop for the time of a block, such as a write. The timer then tries again.

    Yields:
        Nothing.
    """
    global _holds
    _holds += 1
    try:
        yield
    finally:
        _holds -= 1


@contextmanager
def time_limit(seconds: float) -> Iterator[None]:
    """Stop the block when it runs for longer than ``seconds``. For the main thread only.

    Args:
        seconds: The limit, more than 0.

    Yields:
        Nothing.

    Raises:
        SourceHung: The block reached the limit, also when it swallowed the stop and ended.
    """
    stopped = False

    def stop(_signal: int, _frame: object) -> None:
        """Raise in the block, unless it holds the stop back.

        Args:
            _signal: The signal's number, unused.
            _frame: Where the block is, unused.

        Raises:
            _Stop: The limit has passed.
        """
        nonlocal stopped
        if not _holds:
            stopped = True
            raise _Stop

    before = signal.signal(signal.SIGALRM, stop)
    try:
        signal.setitimer(signal.ITIMER_REAL, seconds, AGAIN)
        yield
    except _Stop:
        pass  # the check below raises for it
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, before)
    if stopped:
        raise SourceHung(f"stopped after {seconds:.0f} s")


class SourceLimit:
    """The time that each source may lose to failed fetches in one tick, and may use in all.

    A fetch that fails or hangs loses the time that it took. Every fetch uses its time, so a
    source that answers slowly can't take the whole tick (#4805). A source with no time left
    fails at once, so its other series don't each wait for the limit. The next tick has
    a new limit and tries again. In a dataset of :data:`BY_FAMILY`, each family of symbols is a
    source of its own.
    """

    def __init__(self, seconds: float = LIMIT, total: float = TOTAL) -> None:
        """Start with no time lost or used.

        Args:
            seconds: The time that each source may lose.
            total: The time that each source may use, lost or not.
        """
        self.seconds, self.total = seconds, total
        self.lost: dict[str, float] = {}
        self.used: dict[str, float] = {}

    def guard(self, dataset: str, fetch: Callable[P, T]) -> Callable[P, T]:
        """Put a source's fetcher under the limit.

        Args:
            dataset: The source's dataset id. In :data:`BY_FAMILY`, the first argument of
                ``fetch`` must be the symbol.
            fetch: The fetcher, or any function that reads the source.

        Returns:
            The same function, which raises :class:`SourceHung` when the source has no time left.
        """

        @functools.wraps(fetch, updated=())
        def guarded(*args: P.args, **kwargs: P.kwargs) -> T:
            """Call ``fetch`` with the time that its source has left.

            Args:
                args: Its arguments.
                kwargs: Its named arguments.

            Returns:
                What it returns.

            Raises:
                SourceHung: The source had no time left, or used it up.
            """
            source = dataset
            if dataset in BY_FAMILY:
                source = f"{dataset}/{str(args[0]).partition('.')[0]}"
            lost, used = self.lost.get(source, 0.0), self.used.get(source, 0.0)
            if lost >= self.seconds:
                raise SourceHung(f"{source} lost {self.seconds:.0f} s in this tick")
            if used >= self.total:
                raise SourceHung(f"{source} used {self.total:.0f} s in this tick")
            started = time.monotonic()
            try:
                with time_limit(min(self.seconds - lost, self.total - used)):
                    return fetch(*args, **kwargs)
            except SourceHung:
                # The timer and this clock can differ a little, so set the whole limit.
                self.lost[source] = self.seconds
                raise
            except Exception:
                self.lost[source] = lost + time.monotonic() - started
                raise
            finally:
                self.used[source] = used + time.monotonic() - started

        return guarded
