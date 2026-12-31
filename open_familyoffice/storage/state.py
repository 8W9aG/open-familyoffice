"""The store's state: the time of each series' last pull and of each unit's last action.

``state.json`` holds it. A batch (:meth:`TickState.batch`) appends its updates to the journal,
``state.jsonl``, and folds them into ``state.json`` once, at its end (#2229). A store that
several processes write at once folds under a lock (#3198).
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from open_familyoffice.storage.files import hold_locks, write_atomic

STATE = "state.json"  # each series' last pull and each unit's last action
CORRECTIONS = "corrections"  # the kind of action that notes a series' last correction (#4892)
HISTORY = "history"  # the kind of action that notes a series' whole history as read (#2762)
JOURNAL = "state.jsonl"  # a batch's updates that STATE doesn't have yet (TickState.batch)


def _apply(state: dict[str, dict[str, str]], update: dict[str, str]) -> None:
    """Set one update's time in a state.

    Args:
        state: The state (:meth:`TickState._state`), which this changes.
        update: ``{"section", "name", "at"}``, a line of the journal.
    """
    state[update["section"]][update["name"]] = update["at"]


class TickState:
    """The store's state. :class:`open_familyoffice.store.store.Store` gives the root and files."""

    root: Path  # the store's folder
    _append: Callable[..., None]  # appends records to a JSON-lines file under the root

    def __init__(self, locked: bool = False) -> None:
        """Start with no batch open.

        Args:
            locked: True when other processes can fold the state at the same time. Then
                :meth:`_fold` reads and writes ``state.json`` under a lock, so that no
                process's update is lost (#3198).
        """
        self.locked = locked
        self._held: dict[str, dict[str, str]] | None = None  # the state in a batch, else None
        self._updates: list[dict[str, str]] = []  # the open batch's own updates, in order

    def _state(self) -> dict[str, dict[str, str]]:
        """The state on disk: ``state.json``, or an empty state, with the journal's updates.

        A run that was cut off can leave a part of a line at the journal's end. Only a line
        with its newline is complete, so that part is left out.

        Returns:
            ``{"pulls": {series: time}, "actions": {kind/unit: time}}``.
        """
        # The journal first. If another process folds it in between the two reads, then
        # state.json has its updates already, and to set them again changes nothing.
        try:
            path = self.root / JOURNAL
            journal = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: ASCII
        except FileNotFoundError:
            journal = ""
        path = self.root / STATE
        state: dict[str, dict[str, str]] = {"pulls": {}, "actions": {}}
        if path.is_file():
            text = path.read_text(encoding="utf-8")  # pragma: no mutate, equivalent: it is ASCII
            state = json.loads(text)
        for line in journal.split("\n")[:-1]:
            _apply(state, json.loads(line))
        return state

    def _fold(self, updates: list[dict[str, str]]) -> None:
        """Write the state on disk with ``updates`` to ``state.json``, and remove the journal.

        It reads the state again first, so it keeps what another process wrote meanwhile. For
        a :attr:`locked` store, the read and the write hold one lock, so that no other
        process writes between them.

        Args:
            updates: The updates to add, in order.
        """
        with hold_locks(self.root, [STATE] if self.locked else []):
            state = self._state()
            for update in updates:
                _apply(state, update)
            # A whole new file, swapped in, so a tick cut off mid-write leaves the old one.
            write_atomic(self.root / STATE, json.dumps(state, indent=1, sort_keys=True) + "\n")
            (self.root / JOURNAL).unlink(missing_ok=True)

    @contextmanager
    def batch(self) -> Iterator[None]:
        """Make each state update inside the block cheap, however many series there are (#2229).

        Without a batch, each update rewrites all of ``state.json``. Inside one, an update
        appends one line to the journal, and a read uses a copy in memory. The end of the
        block folds the updates into ``state.json`` in one write, also after an error. When the
        process is cut off, the journal keeps the updates, and the next reader adds them.

        A batch inside a batch of the same store is part of the outer one.

        Yields:
            Nothing.
        """
        if self._held is not None:
            yield
            return
        if (self.root / JOURNAL).is_file():  # a cut-off run's: a part of a line can end it
            self._fold([])
        self._held = self._state()
        try:
            yield
        finally:
            updates, self._held, self._updates = self._updates, None, []
            if updates:
                self._fold(updates)

    def _set(self, section: str, key: str, now: datetime) -> None:
        """Set one time in the state: in the journal inside a batch, else in ``state.json``.

        Args:
            section: "pulls" or "actions".
            key: The series' or the unit's key.
            now: The time.
        """
        update = {"section": section, "name": key, "at": now.isoformat()}
        if self._held is None:
            self._fold([update])
            return
        self._append(Path(JOURNAL), update)
        self._updates.append(update)
        _apply(self._held, update)

    def _get(self, section: str, key: str) -> datetime | None:
        """One time from the state, or None.

        Args:
            section: "pulls" or "actions".
            key: The series' or the unit's key.

        Returns:
            The time, or None if it was never set.
        """
        state = self._state() if self._held is None else self._held
        value = state[section].get(key)
        return None if value is None else datetime.fromisoformat(value)
