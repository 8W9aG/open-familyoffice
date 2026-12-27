"""The meetings that ``opec`` turns into events, read from OPEC's press releases (#1403).

opec.org refuses automated reads. The maintainer chose to read archive.org's copies once. The
copies hold OPEC's list of releases for each year from 2002 to 2025, and releases up to
1 December 2026. Each row here is from a release's own text, and each day is a day in Vienna.

The releases leave gaps:

- The 8th OPEC+ meeting, on 6 March 2020, has a notice but no release about its end. The
  159th Conference, on 8 June 2011, has only its opening address. Neither has a decision here.
- No release about the Conference's 184th to 186th, 188th or 191st meeting was found. The
  187th and the 190th are known from their notices alone.
- A release can give a new day only after the meeting was held on it. Then the meeting has no
  notice here, and its old day counts in :data:`WITHDRAWN` until it passes or the meeting ends.
- A meeting over two days, such as that of 9 and 10 September 2008, was announced for its
  first day alone. So its first day is in :data:`WITHDRAWN`, and its last has no notice.
- Three releases leave the direction to a table that the copies lack. Those of 5 January and
  1 April 2021 raised production, as the release of 1 June 2021 says of them. That of 4 June
  2023 set 40.46 million barrels a day for 2024, less than the level of November 2022.
- The meeting of 9 April 2020 ran past midnight: the next one's release dates it 9 and 10
  April. So its decision is on the 10th.
- The voluntary cuts' release of 29 November 2026 gives its next meeting as 6 September 2026,
  which is an error. So that day is not here.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

CONFERENCE = "conference"  # the OPEC Conference, or a consultative meeting of it
PLUS = "opec_plus"  # the OPEC and non-OPEC ministerial meeting, from December 2016
VOLUNTARY = "voluntary"  # the countries that cut voluntarily since April 2023, on their own
BODIES = (CONFERENCE, PLUS, VOLUNTARY)


@dataclass(frozen=True)
class Meeting:
    """One day on which ministers met, or announced a change together.

    Attributes:
        day: The day. A meeting that took two days with one release has its last day. One that
            adjourned has a row for each day.
        body: One of :data:`BODIES`.
        told: The day of the first release that gave this day, or None when none did before.
        action: What it decided on production: 1 to raise it, -1 to lower it, and 0 to leave
            it, or to go on with the plan so far. None when it left that to another meeting,
            decided nothing, or no release about it was found.
        change: The decision's size in million barrels a day, as the release gives it, or None
            when it gives none. It can be from an older baseline, such as the 4.2 of December
            2008. So the sizes don't add up to a level.
    """

    day: date
    body: str
    told: date | None = None
    action: int | None = None
    change: float | None = None


MEETINGS: tuple[Meeting, ...] = (
    Meeting(date(2002, 3, 15), CONFERENCE, None, 0, 0.0),
    Meeting(date(2002, 6, 26), CONFERENCE, date(2002, 3, 15), 0, 0.0),
    Meeting(date(2002, 9, 19), CONFERENCE, date(2002, 8, 8), 0, 0.0),
    Meeting(date(2002, 12, 12), CONFERENCE, date(2002, 9, 19), -1),
    Meeting(date(2003, 1, 12), CONFERENCE, None, 1, 1.5),
    Meeting(date(2003, 3, 11), CONFERENCE, date(2002, 9, 19), 0, 0.0),
    Meeting(date(2003, 4, 24), CONFERENCE, None, -1, -2.0),
    Meeting(date(2003, 6, 11), CONFERENCE, date(2003, 4, 24), 0, 0.0),
    Meeting(date(2003, 7, 31), CONFERENCE, date(2003, 6, 11), 0, 0.0),
    Meeting(date(2003, 9, 24), CONFERENCE, date(2003, 3, 11), -1),
    Meeting(date(2003, 12, 4), CONFERENCE, date(2003, 9, 24), 0, 0.0),
    Meeting(date(2004, 2, 10), CONFERENCE, date(2003, 12, 4), -1, -1.0),
    Meeting(date(2004, 3, 31), CONFERENCE, date(2003, 12, 4), 0, 0.0),
    Meeting(date(2004, 6, 3), CONFERENCE, date(2003, 12, 4), 1, 2.0),
    Meeting(date(2004, 9, 15), CONFERENCE, date(2004, 3, 31), 1, 1.0),
    Meeting(date(2004, 12, 10), CONFERENCE, date(2004, 9, 15), -1, -1.0),
    Meeting(date(2005, 1, 30), CONFERENCE, date(2004, 12, 10), 0, 0.0),
    Meeting(date(2005, 3, 16), CONFERENCE, date(2004, 9, 15), 1, 0.5),
    Meeting(date(2005, 6, 15), CONFERENCE, None, 1, 0.5),
    Meeting(date(2005, 9, 20), CONFERENCE, None, 0, 0.0),
    Meeting(date(2005, 12, 12), CONFERENCE, date(2005, 9, 20), 0, 0.0),
    Meeting(date(2006, 1, 31), CONFERENCE, date(2005, 12, 12), 0, 0.0),
    Meeting(date(2006, 3, 8), CONFERENCE, date(2005, 9, 20), 0, 0.0),
    Meeting(date(2006, 6, 1), CONFERENCE, date(2006, 3, 8), 0, 0.0),
    Meeting(date(2006, 9, 11), CONFERENCE, date(2006, 3, 8), 0, 0.0),
    Meeting(date(2006, 10, 20), CONFERENCE, None, -1, -1.2),
    Meeting(date(2006, 12, 14), CONFERENCE, date(2006, 9, 11), -1, -0.5),
    Meeting(date(2007, 3, 15), CONFERENCE, date(2006, 9, 11), 0, 0.0),
    Meeting(date(2007, 9, 11), CONFERENCE, date(2007, 3, 15), 1, 0.5),
    Meeting(date(2007, 12, 5), CONFERENCE, date(2007, 3, 15), 0, 0.0),
    Meeting(date(2008, 2, 1), CONFERENCE, date(2007, 12, 5), 0, 0.0),
    Meeting(date(2008, 3, 5), CONFERENCE, date(2007, 9, 11), 0, 0.0),
    Meeting(date(2008, 9, 10), CONFERENCE, None, 0, 0.0),
    Meeting(date(2008, 10, 24), CONFERENCE, date(2008, 10, 16), -1, -1.5),
    Meeting(date(2008, 12, 17), CONFERENCE, date(2008, 9, 10), -1, -4.2),
    Meeting(date(2009, 3, 15), CONFERENCE, date(2008, 9, 10), 0, 0.0),
    Meeting(date(2009, 5, 28), CONFERENCE, date(2009, 3, 15), 0, 0.0),
    Meeting(date(2009, 9, 10), CONFERENCE, None, 0, 0.0),
    Meeting(date(2009, 12, 22), CONFERENCE, date(2009, 9, 10), 0, 0.0),
    Meeting(date(2010, 3, 17), CONFERENCE, date(2009, 9, 10), 0, 0.0),
    Meeting(date(2010, 10, 14), CONFERENCE, date(2010, 3, 17), 0, 0.0),
    Meeting(date(2010, 12, 11), CONFERENCE, date(2010, 10, 14), 0, 0.0),
    Meeting(date(2011, 6, 8), CONFERENCE),
    Meeting(date(2011, 12, 14), CONFERENCE, None, 0, 0.0),
    Meeting(date(2012, 6, 14), CONFERENCE, date(2011, 12, 14), 0, 0.0),
    Meeting(date(2012, 12, 12), CONFERENCE, date(2012, 6, 14), 0, 0.0),
    Meeting(date(2013, 5, 31), CONFERENCE, date(2012, 12, 12), 0, 0.0),
    Meeting(date(2013, 12, 4), CONFERENCE, date(2013, 5, 31), 0, 0.0),
    Meeting(date(2014, 6, 11), CONFERENCE, date(2013, 12, 4), 0, 0.0),
    Meeting(date(2014, 11, 27), CONFERENCE, date(2014, 6, 11), 0, 0.0),
    Meeting(date(2015, 6, 5), CONFERENCE, date(2014, 11, 27), 0, 0.0),
    Meeting(date(2015, 12, 4), CONFERENCE, date(2015, 6, 5), 0, 0.0),
    Meeting(date(2016, 6, 2), CONFERENCE, date(2015, 12, 4), 0, 0.0),
    Meeting(date(2016, 9, 28), CONFERENCE, None, -1),
    Meeting(date(2016, 11, 30), CONFERENCE, date(2016, 6, 2), -1, -1.2),
    Meeting(date(2016, 12, 10), PLUS, None, -1, -0.558),
    Meeting(date(2017, 5, 25), CONFERENCE, date(2016, 11, 30)),
    Meeting(date(2017, 5, 25), PLUS, None, 0, 0.0),
    Meeting(date(2017, 11, 30), CONFERENCE, date(2017, 5, 25)),
    Meeting(date(2017, 11, 30), PLUS, None, 0, 0.0),
    Meeting(date(2018, 6, 22), CONFERENCE, date(2017, 12, 1), 1),
    Meeting(date(2018, 6, 23), PLUS, date(2018, 6, 22), 1),
    Meeting(date(2018, 12, 6), CONFERENCE),
    Meeting(date(2018, 12, 7), PLUS, None, -1, -1.2),
    Meeting(date(2019, 7, 1), CONFERENCE, None, 0, 0.0),
    Meeting(date(2019, 7, 2), PLUS, date(2019, 7, 1), 0, 0.0),
    Meeting(date(2019, 12, 5), CONFERENCE, date(2019, 7, 1)),
    Meeting(date(2019, 12, 6), PLUS, date(2019, 7, 2), -1, -0.5),
    Meeting(date(2020, 3, 5), CONFERENCE, date(2019, 12, 6)),
    Meeting(date(2020, 3, 6), PLUS, date(2019, 12, 6)),
    Meeting(date(2020, 4, 9), PLUS),
    Meeting(date(2020, 4, 10), PLUS, None, -1, -10.0),
    Meeting(date(2020, 4, 12), PLUS, None, -1, -9.7),
    Meeting(date(2020, 6, 6), CONFERENCE, date(2020, 6, 5)),
    Meeting(date(2020, 6, 6), PLUS, date(2020, 6, 5), 0, 0.0),
    Meeting(date(2020, 11, 30), CONFERENCE, date(2020, 6, 6)),
    Meeting(date(2020, 12, 1), CONFERENCE, date(2020, 11, 30)),
    Meeting(date(2020, 12, 3), PLUS, None, 1, 0.5),
    Meeting(date(2021, 1, 4), PLUS),
    Meeting(date(2021, 1, 5), PLUS, date(2021, 1, 4), 1),
    Meeting(date(2021, 3, 4), PLUS, date(2021, 1, 5), 1, 0.15),
    Meeting(date(2021, 4, 1), PLUS, date(2021, 3, 4), 1),
    Meeting(date(2021, 4, 27), PLUS, None, 0, 0.0),
    Meeting(date(2021, 6, 1), PLUS, date(2021, 4, 27), 0, 0.0),
    Meeting(date(2021, 7, 1), CONFERENCE),
    Meeting(date(2021, 7, 1), PLUS, date(2021, 6, 1)),
    Meeting(date(2021, 7, 2), PLUS, date(2021, 7, 1)),
    Meeting(date(2021, 7, 18), PLUS, date(2021, 7, 17), 1, 0.4),
    Meeting(date(2021, 9, 1), PLUS, date(2021, 7, 18), 1, 0.4),
    Meeting(date(2021, 10, 4), PLUS, date(2021, 9, 1), 1, 0.4),
    Meeting(date(2021, 11, 4), PLUS, date(2021, 10, 4), 1, 0.4),
    Meeting(date(2021, 12, 1), CONFERENCE),
    Meeting(date(2021, 12, 2), PLUS, date(2021, 11, 4), 1, 0.4),
    Meeting(date(2022, 1, 3), CONFERENCE),
    Meeting(date(2022, 1, 4), PLUS, date(2021, 12, 2), 1, 0.4),
    Meeting(date(2022, 2, 2), PLUS, date(2022, 1, 4), 1, 0.4),
    Meeting(date(2022, 3, 2), PLUS, date(2022, 2, 2), 1, 0.4),
    Meeting(date(2022, 3, 31), CONFERENCE),
    Meeting(date(2022, 3, 31), PLUS, date(2022, 3, 2), 1, 0.432),
    Meeting(date(2022, 5, 5), PLUS, date(2022, 3, 31), 1, 0.432),
    Meeting(date(2022, 6, 2), PLUS, date(2022, 5, 5), 1, 0.648),
    Meeting(date(2022, 6, 30), PLUS, date(2022, 6, 2), 1, 0.648),
    Meeting(date(2022, 8, 3), PLUS, date(2022, 6, 30), 1, 0.1),
    Meeting(date(2022, 9, 5), PLUS, date(2022, 8, 3), -1, -0.1),
    Meeting(date(2022, 10, 5), PLUS, date(2022, 9, 5), -1, -2.0),
    Meeting(date(2022, 12, 4), PLUS, date(2022, 10, 5), 0, 0.0),
    Meeting(date(2023, 4, 2), VOLUNTARY, None, -1, -1.157),
    Meeting(date(2023, 6, 4), PLUS, date(2022, 12, 4), -1),
    Meeting(date(2023, 11, 30), CONFERENCE, date(2023, 11, 23)),
    Meeting(date(2023, 11, 30), PLUS, date(2023, 11, 23)),
    Meeting(date(2023, 11, 30), VOLUNTARY, None, -1, -2.2),
    Meeting(date(2024, 3, 3), VOLUNTARY, None, 0, 0.0),
    Meeting(date(2024, 6, 2), PLUS),
    Meeting(date(2024, 6, 2), VOLUNTARY, None, 0, 0.0),
    Meeting(date(2024, 9, 5), VOLUNTARY, None, 0, 0.0),
    Meeting(date(2024, 11, 3), VOLUNTARY, None, 0, 0.0),
    Meeting(date(2024, 12, 5), PLUS, date(2024, 11, 28)),
    Meeting(date(2024, 12, 5), VOLUNTARY, None, 0, 0.0),
    Meeting(date(2024, 12, 10), CONFERENCE, date(2024, 12, 5)),
    Meeting(date(2025, 3, 3), VOLUNTARY, None, 1),
    Meeting(date(2025, 4, 3), VOLUNTARY, None, 1, 0.411),
    Meeting(date(2025, 5, 3), VOLUNTARY, None, 1, 0.411),
    Meeting(date(2025, 5, 28), CONFERENCE, date(2024, 12, 10)),
    Meeting(date(2025, 5, 28), PLUS, date(2024, 12, 5), 0, 0.0),
    Meeting(date(2025, 5, 31), VOLUNTARY, None, 1, 0.411),
    Meeting(date(2025, 7, 5), VOLUNTARY, None, 1, 0.548),
    Meeting(date(2025, 8, 3), VOLUNTARY, date(2025, 7, 5), 1, 0.547),
    Meeting(date(2025, 9, 7), VOLUNTARY, date(2025, 8, 3), 1, 0.137),
    Meeting(date(2025, 10, 5), VOLUNTARY, date(2025, 9, 7), 1, 0.137),
    Meeting(date(2025, 11, 2), VOLUNTARY, date(2025, 10, 5), 1, 0.137),
    Meeting(date(2025, 11, 30), PLUS, date(2025, 5, 28)),
    Meeting(date(2025, 11, 30), VOLUNTARY, date(2025, 11, 2), 0, 0.0),
    Meeting(date(2026, 1, 4), VOLUNTARY, date(2025, 11, 30), 0, 0.0),
    Meeting(date(2026, 2, 1), VOLUNTARY, date(2026, 1, 4), 0, 0.0),
    Meeting(date(2026, 3, 1), VOLUNTARY, date(2026, 2, 1), 1, 0.206),
    Meeting(date(2026, 4, 5), VOLUNTARY, date(2026, 3, 1), 1, 0.206),
    Meeting(date(2026, 5, 3), VOLUNTARY, date(2026, 4, 5), 1, 0.188),
    Meeting(date(2026, 6, 7), PLUS, date(2025, 11, 30)),
    Meeting(date(2026, 6, 7), VOLUNTARY, date(2026, 5, 3), 1, 0.188),
    Meeting(date(2026, 7, 5), VOLUNTARY, date(2026, 6, 7), 1, 0.188),
    Meeting(date(2026, 8, 2), VOLUNTARY, date(2026, 7, 5), 1, 0.188),
    Meeting(date(2026, 9, 6), VOLUNTARY, date(2026, 8, 2), 0, 0.0),
    Meeting(date(2026, 10, 4), VOLUNTARY, date(2026, 9, 6), 0, 0.0),
    Meeting(date(2026, 10, 12), PLUS),
    Meeting(date(2026, 11, 1), VOLUNTARY, date(2026, 10, 4), 0, 0.0),
    Meeting(date(2026, 11, 29), PLUS, date(2026, 6, 7)),
    Meeting(date(2026, 11, 29), VOLUNTARY, date(2026, 11, 1)),
    Meeting(date(2027, 6, 6), PLUS, date(2026, 11, 29)),
)  # fmt: skip

# The days that were given for a meeting and then given up. Each row has the day, the day of the
# release that gave it, and the day on which it stopped counting.
WITHDRAWN: tuple[tuple[date, date, date], ...] = (
    (date(2002, 9, 18), date(2002, 3, 15), date(2002, 8, 8)),
    (date(2004, 3, 10), date(2003, 9, 24), date(2003, 12, 4)),
    (date(2004, 7, 21), date(2004, 6, 3), date(2004, 7, 15)),
    (date(2005, 6, 7), date(2005, 3, 16), date(2005, 6, 7)),
    (date(2005, 9, 19), date(2005, 3, 16), date(2005, 9, 19)),
    (date(2008, 9, 9), date(2008, 3, 5), date(2008, 9, 9)),
    (date(2008, 11, 18), date(2008, 10, 9), date(2008, 10, 16)),
    (date(2009, 9, 9), date(2009, 3, 15), date(2009, 9, 9)),
    (date(2011, 6, 2), date(2010, 12, 11), date(2011, 6, 2)),
    (date(2018, 12, 3), date(2018, 6, 22), date(2018, 12, 3)),
    (date(2018, 12, 4), date(2018, 6, 23), date(2018, 12, 4)),
    (date(2019, 6, 25), date(2019, 3, 18), date(2019, 6, 25)),
    (date(2020, 6, 9), date(2019, 12, 6), date(2020, 6, 5)),
    (date(2020, 6, 10), date(2019, 12, 6), date(2020, 6, 5)),
    (date(2020, 12, 1), date(2020, 6, 6), date(2020, 12, 1)),
    (date(2021, 4, 28), date(2021, 4, 1), date(2021, 4, 27)),
    (date(2021, 7, 5), date(2021, 7, 2), date(2021, 7, 5)),
    (date(2023, 11, 26), date(2023, 6, 4), date(2023, 11, 23)),
    (date(2024, 6, 1), date(2023, 11, 30), date(2024, 6, 1)),
    (date(2024, 12, 1), date(2024, 6, 2), date(2024, 11, 28)),
    (date(2025, 5, 5), date(2025, 4, 3), date(2025, 5, 3)),
    (date(2025, 6, 1), date(2025, 5, 3), date(2025, 5, 31)),
    (date(2025, 7, 6), date(2025, 5, 31), date(2025, 7, 5)),
)  # fmt: skip
