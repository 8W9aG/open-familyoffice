"""Upcoming AFL matches from Squiggle, as rows of the football match table (#3509).

AFL Tables (:mod:`afl`) lists only completed matches. Squiggle gives each season's whole fixture,
from about four months before its first match. :func:`upcoming` gives a row, in the shape of
:func:`afl.rows`, for each match that has not started. So ``betting.from_row`` reads them with no
change.

**The names and the times.** Squiggle's club and venue names are AFL Tables' names. The kick-off
comes from Squiggle's Unix time. The 218 matches of 2026 have the same date at the venue, teams,
kick-off, venue, finals flag and score in both sources.

**A match with no row.** The AFL sets the dates of the last rounds during the season. Until then,
Squiggle gives every match of such a round the same local start time. In December 2026, rounds
17 to 24 of 2027 were like this. That time is false, so :func:`upcoming` leaves the round out
(:func:`_unset`). It also leaves out a final whose teams are not known.

**The use of the API.** Squiggle is free. Its rules say that a client's User-Agent must name the
client and give a contact e-mail address. The maintainer sets it in :data:`AGENT`, and with none
there is no request (:func:`agent`). A role address names no person. The rules also ask a client
to keep replies and to ask rarely. So :func:`games` keeps each season's reply in the store. It
asks again only when the reply is :data:`EVERY` old. The hourly tick doesn't read Squiggle: The
Odds API gives it the kick-off of each match that it can bet on.
"""

from __future__ import annotations

import json
import os
import urllib.request
from collections.abc import Callable, Sequence
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.data.markets import afl, web
from open_familyoffice.data.markets.fetchers import FetchSkipped
from open_familyoffice.storage.files import write_atomic

DATASET = "squiggle"  # the dataset's id in registry/datasets/
URL = "https://api.squiggle.com.au/?q=games;year={season};format=json"
AGENT = "SQUIGGLE_USER_AGENT"  # the environment variable of the User-Agent, with its contact
MAX_BYTES = 2 * 1024 * 1024  # the most a season's reply may hold: one is about 100 KB
EVERY = timedelta(hours=12)  # how old a kept reply must be before the next request
FIXTURES = "fixtures"  # the store's folder of the kept replies


def agent() -> str:
    """The User-Agent of a request, from the environment.

    Returns:
        The value of :data:`AGENT`.

    Raises:
        FetchSkipped: The value has no well-formed e-mail address, or isn't set. The message
            doesn't give the value, because it is a contact.
    """
    value = os.environ.get(AGENT, "")
    if not any(web.CONTACT.fullmatch(word) for word in value.split()):
        raise FetchSkipped(f"no contact: set {AGENT} to '<name> <address>', as Squiggle requires")
    return value


def fetch(season: int) -> list[dict[str, Any]]:
    """Download one season's games from Squiggle, with the contact of :func:`agent`.

    Args:
        season: The season's year, such as 2027.

    Returns:
        The games, as Squiggle gives them.
    """
    url = URL.format(season=season)
    # urllib writes a header's name in one case, so a mutant of the name's case is equivalent.
    headers = {"User-Agent": agent()}  # pragma: no mutate
    request = urllib.request.Request(url, headers=headers)  # noqa: S310 (fixed https host)
    with urllib.request.urlopen(request, timeout=60) as response:  # noqa: S310 (fixed https host)
        found: list[dict[str, Any]] = json.loads(web.read(response, url, MAX_BYTES))["games"]
    return found


def games(root: Path, season: int, now: datetime,
          get: Callable[[int], list[dict[str, Any]]] = fetch) -> list[dict[str, Any]]:  # fmt: skip
    """One season's games, from the kept reply, or from Squiggle when that is old.

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        season: The season's year.
        now: The time now, with a time zone.
        get: Downloads the games (:func:`fetch`).

    Returns:
        The games, as Squiggle gives them.
    """
    path = root / FIXTURES / f"{afl.DIVISION}-{season}.json"
    if path.is_file():
        kept = json.loads(path.read_bytes())
        if now - datetime.fromisoformat(kept["pulled"]) < EVERY:
            found: list[dict[str, Any]] = kept["games"]
            return found
    found = get(season)
    write_atomic(path, json.dumps({"pulled": now.isoformat(), "games": found}))
    return found


def _unset(found: Sequence[dict[str, Any]]) -> set[int]:
    """The rounds whose times are not set: two or more matches, all at one local start time.

    Args:
        found: A season's games.

    Returns:
        The numbers of the rounds.
    """
    starts: dict[int, list[str]] = {}
    for game in found:
        starts.setdefault(game["round"], []).append(game["localtime"])
    return {n for n, times in starts.items() if len(times) > 1 and len(set(times)) == 1}


def upcoming(found: Sequence[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    """The matches that have not started, as match rows.

    Args:
        found: A whole season's games (:func:`games`). A part of a round can look like a round
            whose times are not set.
        now: The time now, with a time zone.

    Returns:
        One row per match that starts after ``now``, in the order of the kick-offs. A row has the
        fields of :func:`afl.rows`. Its date is the date at the venue. Its points, its quarters
        and its attendance are None, and its ``odds`` are empty. A match has no row when its
        teams are not known, or when its round's times are not set.
    """
    unset = _unset(found)
    out = []
    for game in found:
        kickoff = datetime.fromtimestamp(game["unixtime"], UTC)
        if kickoff <= now or game["round"] in unset or not (game["hteam"] and game["ateam"]):
            continue
        out.append({
            "division": afl.DIVISION, "season": str(game["year"]), "date": game["localtime"][:10],
            "kickoff": kickoff.isoformat(), "home": game["hteam"], "away": game["ateam"],
            "home_goals": None, "away_goals": None, "home_quarters": None, "away_quarters": None,
            "venue": game["venue"], "attendance": None, "final": game["is_final"] > 0,
            "odds": {},
        })  # fmt: skip
    return sorted(out, key=lambda row: row["kickoff"])
