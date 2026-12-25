"""Ask the Modal Volume again after its rate limit refuses a read (#3953, #3963).

Modal's client asks again after a lost connection, but not after a rate limit. The site's copy of
the store (``scripts/store_from_volume.py``) and the shared simulations
(``phases.simulation_volume``) both read through :func:`patiently`.
"""

from __future__ import annotations

import sys
import time
from collections.abc import Callable
from typing import TypeVar

# The waits after Modal refuses a read for its rate limit, in seconds. Modal gives no time to
# wait. Together they are under 4 minutes, and the deploy job may run for 60.
PAUSES = (15, 30, 60, 120)
T = TypeVar("T")


def patiently(read: Callable[[], T]) -> T:
    """What ``read`` gives, asked again after each of :data:`PAUSES` at Modal's rate limit.

    An error of another kind goes to the caller at once. So does the rate limit's own error when
    it outlasts the waits.

    Args:
        read: Reads from the Volume. It must be safe to call again after it fails halfway.

    Returns:
        Its result.
    """
    from modal.exception import ResourceExhaustedError  # noqa: PLC0415 (only a remote read needs it)

    for pause in PAUSES:
        try:
            return read()
        except ResourceExhaustedError as error:
            print(f"{error} Asking again in {pause} seconds.", file=sys.stderr, flush=True)
        time.sleep(pause)
    return read()
