"""What a rule may read of a strategy's data, as a protocol (moved from ``rules.feed``, #5189)."""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Protocol


class Readings(Protocol):
    """What a strategy may read: ``strategies.Data``."""

    registry: Any  # the registry, whose currency pairs name their rates for ``carry`` (#1415)
    series: Mapping[Any, list[Any]]
    splits: Any  # gives the splits that a price series carries, or None (storage.split_basis)

    def ticker(self, ticker: str) -> list[Any]:
        """The bars of a ticker's first source.

        Args:
            ticker: The ticker's id.

        Returns:
            The bars, in time order.
        """

    def filed(self, ticker: str, field: str) -> list[Any]:
        """The bars of one field of a ticker's filings in ``sec-xbrl`` (#828).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``xbrl.NAMES``.

        Returns:
            The bars, in time order, or none.
        """

    def text(self, ticker: str, field: str) -> list[Any]:
        """The bars of one measure of a ticker's 10-K and 10-Q text in ``sec-text`` (#1255).

        Args:
            ticker: The ticker's id.
            field: The measure, one of ``filings.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def emotion(self, ticker: str, name: str) -> list[Any]:
        """The jumps in one emotion in the news about a ticker, from ``gdelt`` (#1986).

        Args:
            ticker: The ticker's id.
            name: The emotion, one of ``emotions.EMOTIONS``.

        Returns:
            The jumps, each with ``value`` and its ``store.KNOWN``, in time order, or none.
        """

    def insider(self, ticker: str, field: str) -> list[Any]:
        """The bars of one field of a ticker's Form 4 filings in ``sec-insiders`` (#908).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``insiders.FIELDS``.

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def article(self, ticker: str) -> str | None:
        """The title of a ticker's English Wikipedia article, whose views ``views`` reads (#1334).

        Args:
            ticker: The ticker's id.

        Returns:
            The title, or None when the ticker names no article.
        """

    def earnings(self, ticker: str, field: str) -> list[Any]:
        """The bars of one post-earnings surprise field at each Item 2.02 release (#915).

        Args:
            ticker: The ticker's id.
            field: The field, one of ``earnings.FIELDS`` (``change`` or ``sue``).

        Returns:
            The bars, each with ``value``, in time order, or none.
        """

    def member(self, ticker: str, index: str) -> list[Any]:
        """The bars of a ticker's membership of an index (#865).

        Args:
            ticker: The ticker's id.
            index: The index, such as ``sp100``.

        Returns:
            The bars, in time order, or none.
        """

    def since(self, ticker: str, event: str) -> list[Any]:
        """Calendar days from a ticker's spin-off event date to each of its price bars (#829).

        Args:
            ticker: The ticker's id.
            event: The event, one of ``spec.EVENTS``.

        Returns:
            The bars, each with ``days``, in time order, or none.
        """

    def released(self, dataset: str, symbol: str) -> Mapping[float, float]:
        """When each bar of a series first became visible (:func:`vintages.released`, #1074).

        Args:
            dataset: The series' dataset.
            symbol: Its symbol there.

        Returns:
            Each bar's time and its first visibility, in seconds since 1970, or an empty map
            when the reader doesn't know.
        """
