"""AFL odds from aussportsbetting's spreadsheet, kept in the AFL match rows (#3507).

aussportsbetting.com publishes ``afl.xlsx``: one row for each AFL match from June 2009, with its
prices. The site is behind a Cloudflare challenge, so the maintainer downloads the file in a
browser. It waits in the Volume's inbox (:data:`INBOX`), and :func:`import_file` reads it.

**The terms.** The file's ``Notes`` sheet says: "This data set is intended for personal use
only. Do not make this data available on another website." It also says: "It is a condition of
use that you do not rely upon the information provided in this spreadsheet when making
wagering decisions." So the prices stay private on the Modal Volume, the site shows only
results derived from them, and no live bet may rest on them.

**The prices.** A row keeps each price in ``odds`` as ``<book>.<stage>.<outcome>``, the shape of
:mod:`football`:

- The open, minimum, maximum and close prices start on 22 March 2013. They are Pinnacle's
  (``PS``) before :data:`BET365_FROM` and bet365's (``B365``) from that day, as the sheet's
  header says. The stages are :data:`football.PRE <football.PRE>` (open),
  :data:`football.CLOSING <football.CLOSING>` (close), :data:`MIN` and :data:`MAX`.
- The head-to-head outcomes are ``H`` and ``A``. The line is ``H_line`` and ``A_line``, in
  points, with its prices ``H_line_odds`` and ``A_line_odds``. The total score line is
  ``total``, with its prices ``over`` and ``under``. The notes say that a line's or a total's
  "Min" and "Max" are each a pair with a price. So a "Min" price can be above a "Max" price.
- ``Avg.closing.H`` and ``Avg.closing.A`` are Odds Portal's average head-to-head prices, from
  every match. ``odds_bookmakers`` is the number of bookmakers in that average. The sheet does
  not say when Odds Portal took them. Its results pages show each bookmaker's last price before
  the match, so they are kept as closing prices.
- ``odds_note`` is the sheet's note on the match, such as "Data supply issue. Closing figures
  aren't reliable.", or None.

**The time of the prices.** The sheet gives no time for any price. An open price is the first
price the bookmaker gave, some days before the match, so it can be known before the match. A
close price is the last price before the start, so it can be known only at the start. A minimum
or a maximum is known only after the close. :meth:`betting.Match.blind` keeps only ``.pre.``
prices, so it drops the closing, minimum and maximum prices.

**The join.** :data:`TEAMS` maps the sheet's club names to AFL Tables' names. A sheet row joins
the AFL Tables row with the same date and teams. When there is none, it joins the one AFL
Tables row with the same teams a day before or after. One example: the sheet dates the
elimination final of 28 August 2026 on the 29th.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any

from open_familyoffice.data.markets import afl, aqr, football

DATASET = "aussportsbetting"  # the dataset's id in registry/datasets/
INBOX = Path("inbox") / DATASET  # where the file waits on the Volume, under the store's root
FILE = "afl.xlsx"  # the file's name in the inbox
SHEET = "Data"  # the sheet of the matches
DATE, HOME, AWAY = "Date", "Home Team", "Away Team"  # the columns a row can't do without
BOOKMAKERS, NOTES = "Bookmakers Surveyed", "Notes"
EPOCH = date(1899, 12, 30)  # day 0 of the workbook's dates
BET365_FROM = date(2018, 4, 2)  # the first day of bet365's prices; Pinnacle's before it
PINNACLE, BET365, AVERAGE = "PS", "B365", "Avg"  # the book codes, as football-data's
MIN, MAX = "min", "max"  # the stages of the lowest and the highest price
# Each stage word of the sheet's column names, and its stage.
STAGES = {"Open": football.PRE, "Close": football.CLOSING, "Min": MIN, "Max": MAX}
# Each column's name before its stage word, and its outcome.
OUTCOMES = {
    "Home Odds": "H", "Away Odds": "A",
    "Home Line": "H_line", "Away Line": "A_line",
    "Home Line Odds": "H_line_odds", "Away Line Odds": "A_line_odds",
    "Total Score": "total", "Total Score Over": "over", "Total Score Under": "under",
}  # fmt: skip
# Odds Portal's average head-to-head prices, with no stage word, and their keys.
AVERAGES = {"Home Odds": f"{AVERAGE}.{football.CLOSING}.H",
            "Away Odds": f"{AVERAGE}.{football.CLOSING}.A"}  # fmt: skip
# The sheet's name of each club, and AFL Tables' name (afl.ODDS_API_TEAMS has each club).
TEAMS = {
    "Adelaide": "Adelaide", "Brisbane": "Brisbane Lions", "Carlton": "Carlton",
    "Collingwood": "Collingwood", "Essendon": "Essendon", "Fremantle": "Fremantle",
    "Geelong": "Geelong", "Gold Coast": "Gold Coast", "GWS Giants": "Greater Western Sydney",
    "Hawthorn": "Hawthorn", "Melbourne": "Melbourne", "North Melbourne": "North Melbourne",
    "Port Adelaide": "Port Adelaide", "Richmond": "Richmond", "St Kilda": "St Kilda",
    "Sydney": "Sydney", "West Coast": "West Coast", "Western Bulldogs": "Western Bulldogs",
}  # fmt: skip
WORKBOOK = b"PK"  # the first bytes of a workbook, which is a zip


def team(name: str) -> str:
    """AFL Tables' name of a club, from its name in the sheet.

    Args:
        name: The sheet's name, such as "GWS Giants".

    Returns:
        AFL Tables' name, such as "Greater Western Sydney".

    Raises:
        ValueError: The name is not in :data:`TEAMS`.
    """
    if name not in TEAMS:
        raise ValueError(f"club {name!r} is not in aussportsbetting.TEAMS")
    return TEAMS[name]


def _prices(row: dict[str, str], columns: dict[str, str], day: date) -> dict[str, float]:
    """One sheet row's prices, as ``odds`` keys.

    Args:
        row: The row's cells, by column letters.
        columns: Each column name's letters.
        day: The match's date, which chooses the book.

    Returns:
        Each price that the row has, by its key.
    """
    book = BET365 if day >= BET365_FROM else PINNACLE
    keys = dict(AVERAGES)
    for words, outcome in OUTCOMES.items():
        for word, stage in STAGES.items():
            keys[f"{words} {word}"] = f"{book}.{stage}.{outcome}"
    out = {}
    for name, letters in columns.items():
        if name in keys and (text := row.get(letters)) is not None:
            out[keys[name]] = float(text)
    return out


def _cell(row: dict[str, str], columns: dict[str, str], name: str) -> str | None:
    """One cell's text, by its column's name.

    Args:
        row: The row's cells, by column letters.
        columns: Each column name's letters.
        name: The column's name.

    Returns:
        The text, or None when the cell is empty or the sheet has no such column.
    """
    return row.get(columns[name]) if name in columns else None


def read(data: bytes) -> list[dict[str, Any]]:
    """The sheet's matches, with their prices.

    Args:
        data: The file's bytes.

    Returns:
        One dict for each match, in the sheet's order, with ``date`` (ISO), ``home`` and
        ``away`` (AFL Tables' names), ``odds``, ``odds_bookmakers`` (or None) and
        ``odds_note`` (or None).

    Raises:
        ValueError: The bytes are not a workbook, such as Cloudflare's challenge page, or the
            sheet has no header row with :data:`DATE`, :data:`HOME` and :data:`AWAY`.
    """
    if not data.startswith(WORKBOOK):
        raise ValueError(f"{FILE} is not a workbook. A download behind Cloudflare's challenge "
                         "gives an HTML page: download the file again in a browser")  # fmt: skip
    rows = aqr.cells(data, SHEET)
    needed = {DATE, HOME, AWAY}
    header = next((i for i, row in enumerate(rows) if needed <= set(row.values())), None)
    if header is None:
        raise ValueError(f"sheet {SHEET!r} has no header row with {DATE}, {HOME} and {AWAY}")
    columns = {name: letters for letters, name in rows[header].items()}
    out = []
    for row in rows[header + 1 :]:
        if not (serial := row.get(columns[DATE])):
            continue  # a blank row
        day = EPOCH + timedelta(days=int(float(serial)))
        count = _cell(row, columns, BOOKMAKERS)
        out.append({
            "date": day.isoformat(), "home": team(row[columns[HOME]]),
            "away": team(row[columns[AWAY]]), "odds": _prices(row, columns, day),
            "odds_bookmakers": int(float(count)) if count else None,
            "odds_note": _cell(row, columns, NOTES),
        })  # fmt: skip
    return out


def join(
    found: list[dict[str, Any]], matches: list[dict[str, Any]]
) -> tuple[list[dict[str, Any]], list[str]]:
    """Put the sheet's prices in the AFL Tables rows of the same matches.

    Args:
        found: The sheet's matches (:func:`read`).
        matches: AFL Tables' match rows (:func:`football.read`).

    Returns:
        The AFL Tables rows with the prices, with no ``pulled``, and one line for each sheet
        match with no AFL Tables row. A row keeps its earlier prices that the sheet doesn't give.
    """
    rows = {(m["date"], m["home"], m["away"]): m for m in matches}
    joined, missing = [], []
    for match in found:
        key = (match["date"], match["home"], match["away"])
        if key not in rows:
            day = date.fromisoformat(match["date"])
            # pragma: no mutate, equivalent: day - d over (-1, 1) gives the same two days
            days = [day + timedelta(days=d) for d in (-1, 1)]  # pragma: no mutate
            either = [(d.isoformat(), *key[1:]) for d in days]
            near = [k for k in either if k in rows]
            key = near[0] if len(near) == 1 else key
        if (row := rows.get(key)) is None:
            missing.append(f"{match['date']} {match['home']} v {match['away']}")
            continue
        joined.append({
            **{k: v for k, v in row.items() if k != "pulled"},
            "odds": {**row["odds"], **match["odds"]},
            "odds_bookmakers": match["odds_bookmakers"], "odds_note": match["odds_note"],
        })  # fmt: skip
    return joined, missing


def import_file(root: Path, path: Path, pulled: datetime) -> tuple[int, int, list[str]]:
    """Read the sheet, and keep its prices in the store's AFL match rows.

    A store with no AFL match rows, or no file at ``path``, gives ``FileNotFoundError``. A file
    that is not the sheet gives ``ValueError`` (:func:`read`).

    Args:
        root: The store's root: the Volume's mount, or a local folder.
        path: The file, such as ``<root>/inbox/aussportsbetting/afl.xlsx``.
        pulled: When the rows are kept, with a time zone.

    Returns:
        The sheet's matches, how many rows were new or changed, and one line for each sheet
        match with no AFL Tables row.
    """
    football.require(root, [afl.DIVISION])
    found = read(path.read_bytes())
    joined, missing = join(found, football.read(root, afl.DIVISION, pulled))
    return len(found), football.save(root, afl.DIVISION, joined, pulled), missing
