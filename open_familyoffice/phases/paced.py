"""One progress counter over several runs of ``harness.simulate`` on one market (#3213).

A portfolio's simulate phase runs the portfolio, the look-ahead oracle and each strategy alone,
on the same times. Together they can take an hour. :class:`Paced` wraps the policy of each run,
and counts the periods that the runs have passed on one labinacan ``Progress``. So a log gets a
line a minute with the time left, and a slow run can be told from a hang (#1120).
"""

from __future__ import annotations

from collections.abc import Sequence
from datetime import datetime

from labinacan.progress import Progress

from open_familyoffice.evaluation.benchmarks import Policy


class Paced:
    """Counts the periods of ``runs`` runs over ``times`` on one :class:`Progress`."""

    def __init__(self, what: str, times: Sequence[datetime], runs: int) -> None:
        """Make the counter.

        Args:
            what: What the line counts, for example "<portfolio>: periods simulated".
            times: The market's times, on which each run calls its policy.
            runs: The number of runs.
        """
        self.periods = len(times) - 1
        self.index = {t: i for i, t in enumerate(times)}
        self.progress = Progress(what, runs * self.periods)

    def __call__(self, run: int, policy: Policy) -> Policy:
        """The policy of run ``run`` (from 0), which counts the periods that the runs passed.

        ``harness.simulate`` calls the policy at the start of each period in which it acts. At
        the period that starts at ``times[i]``, run ``run`` has passed ``i`` periods, and the
        runs before it have passed all of theirs.

        Args:
            run: The run's place, from 0.
            policy: The run's policy.

        Returns:
            A policy that gives the same weights as ``policy``.
        """
        offset, progress = run * self.periods, self.progress

        def counted(now: datetime, drifted: dict[str, float]) -> dict[str, float]:
            """Count the periods up to ``now``, then give the policy's weights.

            Args:
                now: The start of the period in which the run acts.
                drifted: The weights drifted to ``now``.

            Returns:
                The weights that ``policy`` gives.
            """
            progress.step(offset + self.index[now] - progress.done)
            return policy(now, drifted)

        return counted

    def finish(self) -> None:
        """Count the periods after each run's last act, so that the count reaches the total."""
        self.progress.step(self.progress.total - self.progress.done)
