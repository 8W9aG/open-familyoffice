---
ticker: MARKET-AHEAD
written: 2026-12-11T13:05:40Z
quarter: 2026Q4
data_through: 2026-12-10
driver: ""
summary: >-
  A countdown, not a price: for each weekday, the weekdays to NYSE's next known holiday,
  early close, option expiry, month end, quarter end and year end, and to the end of the UK
  tax year. Nobody can trade it. It lets a rule act before a calendar event without looking
  ahead, and our copy covers every weekday from 1980. The one strategy that reads it, a
  Treasury trend in payroll week, was rejected.
sources:
  - "Registry dataset macro-calendar, series market.ahead (12,248 weekday bars, 1980-01-01 to 2026-12-10)"
  - registry/tickers/MARKET-AHEAD.yaml
  - registry/datasets/macro-calendar.yaml
  - open_familyoffice/data/macro/market_calendar.py
  - open_familyoffice/data/macro/nyse_calendar.py
  - open_familyoffice/rules/bartime.py
  - "exchange_calendars 4.13.4, its XNYS calendar, as pinned in uv.lock"
  - "backtests/*.json for the units in section 6"
  - https://www.nyse.com/markets/hours-calendars
---

## 1. What it is

`MARKET-AHEAD` is the series `market.ahead` of `macro-calendar`. It is not a price. It has one
bar for each weekday, at 00:00 ET. Each bar has eight fields. Each field is the number of
weekdays from that day to the next event of one kind that is known on that day
(`open_familyoffice/data/macro/market_calendar.py`):

| Field | The next event |
|---|---|
| `holiday` | a weekday with no NYSE session |
| `early_close` | an NYSE early close |
| `expiry` | the monthly equity option expiry: the last session on or before the third Friday |
| `quarterly_expiry` | the expiry of March, June, September or December |
| `month_end` | the last session of the month |
| `quarter_end` | the last session of a quarter |
| `year_end` | the last session of the year |
| `uk_tax_year` | the end of the UK tax year, 00:00 London time on 6 April |

A field is 0 on the event's day and 1 on the eve. It counts weekdays, not sessions, so a
holiday between today and the event still counts as a day. It is 999 when no event of the
kind is known. A rule can't see a bar whose time is still to come. So this series is how a
rule acts on the day before an event, or in a window that ends at one.

The events come from the `exchange_calendars` library's NYSE calendar (XNYS), from 1980
(`open_familyoffice/data/macro/nyse_calendar.py`). NYSE publishes its holidays and early closes for
three years. Its page lists 2026 to 2028, and each early close is at 1:00 p.m. ET
(https://www.nyse.com/markets/hours-calendars). The library and the page agree on every
2026 and 2027 date that this report gives.

The series is untradable. It has no venue, no trading costs and no tax treatment. A rule
uses it to time a position in a tradable ticker.

## 2. Who runs it

Not applicable. The calendar's publisher is the New York Stock Exchange
(https://www.nyse.com/markets/hours-calendars). The project computes the countdown from the
`exchange_calendars` library (section 1).

## 3. The data

`macro-calendar` builds the series with `market_calendar.ahead`. When a day is known
decides the countdown (`registry/datasets/macro-calendar.yaml`):

- A day that a rule gives, such as Christmas, is known from 00:00 ET on 1 January of the
  year before it. NYSE publishes earlier, but the library doesn't record when, so the
  series is never early. A new rule, such as Juneteenth from 2022, is known only from
  1 January of its first year.
- An ad hoc closure or early close is known only from 00:00 ET on the day after it. So the
  countdown never reaches it. The library gives these ad hoc closures (`nyse_calendar.read`):
  - 27 September 1985 and 27 April 1994.
  - 11 to 14 September 2001, 11 June 2004 and 2 January 2007.
  - 29 and 30 October 2012, 5 December 2018 and 9 January 2025. The ad hoc early closes are
  26 December 1997, 31 December 1999 and 26 December 2003.
- An expiry or a period end is known only when each closure and early close that moves it
  is known.

Faults and limits, from the stored series:

- **December 1999 has no month end, quarter end or year end.** The library gives an ad hoc
  early close at 13:00 ET on 31 December 1999. So that period end is never known in
  advance. On 1 December 1999 `month_end` jumps from 0 to 43, the count to 31 January 2000,
  and `quarter_end` and `year_end` count to March and December 2000. A rule that acts at
  each year end misses the end of 1999. This is the only period end from 1980 that the
  countdown never reaches.
- **`early_close` is 999 for two years:** from 25 December 1981 to 31 December 1982, and
  from 25 December 1987 to 30 December 1988. In those spans no early close by rule was known
  for the next year. Its largest count is 515 weekdays. A rule that compares `early_close`
  with a small number is safe. A rule that reads it as a number of days is not.
- **No gaps.** Each weekday from 1 January 1980 to 10 December 2026 has one bar at 00:00 ET,
  12,248 bars. The other seven fields are never 999.
- **No revisions are kept.** The series is computed again from the library at each pull. If
  a library release changes a past day, the series changes with it, and the old values are
  not kept. The library's version is pinned in `uv.lock`.
- **No price.** `scripts/ticker_profile.py MARKET-AHEAD` prints no numbers block, because
  the profile reads a price or a `value` field and this series has neither. So this page has
  no chart and no table of statistics. The counts in this report come from the stored series.
- **What it can't show.** The counts are to NYSE events only. The S&P, MSCI, Russell, VIX,
  SPX weekly and Deribit events are in `market.ahead2` (`MARKET-AHEAD2`), and the central
  banks' meetings in `fomc.ahead` and the other `<bank>.ahead` series. No source keeps the
  day on which NYSE announced each holiday. With a record of NYSE's notices, the series could
  count down to an ad hoc closure, such as a day of mourning, from its announcement.

## 4. How it behaves

The series is a set of sawtooth countdowns. Each field falls by 1 each weekday to 0, and
then jumps to the count to the next event.

- **`expiry`:** 563 zeros, one for each month from January 1980 to November 2026, at most 25
  weekdays apart. Twelve expiries are on a Thursday, because a holiday was on the Friday:
  Good Friday in eleven of them, and Juneteenth on 18 June 2026.
- **`month_end`:** 562 zeros, at most 43 weekdays, in December 1999 (section 3).
- **`holiday`:** 404 zeros, at most 62 weekdays, from early September to Thanksgiving. The
  count of holidays known in advance is 80 in the 1980s, 81 in the 1990s, 88 in the 2000s
  and 89 in the 2010s. In the library, Election Day is a holiday in 1980 only, Martin
  Luther King Jr. Day from 1998, and Juneteenth from 2022.
- **`early_close`:** 81 zeros. In the library the early closes to 1992 are at 14:00 ET, on
  Christmas Eve and, in 1992, the day after Thanksgiving. From 1993 they are at 13:00 ET, on
  the day after Thanksgiving, on Christmas Eve, and on days next to Independence Day.
- **`quarter_end`, `year_end`, `quarterly_expiry` and `uk_tax_year`:** 186, 45, 187 and 47
  zeros, at most 130, 520, 69 and 261 weekdays.

`market.ahead` and the rule language's `month_end` operator do not always agree.
`month_end` reads only the bar's date, and it counts a holiday as a weekday
(`open_familyoffice/rules/bartime.py`). `market.ahead`'s `month_end` counts to the last session. From
1980 to November 2026, the last weekday was a holiday in 11 months:

- Memorial Day on 31 May in 1982, 1993, 1999, 2004, 2010 and 2021.
- Good Friday at the end of March in 1991, 2002, 2013, 2018 and 2024.

In those months the two counts differ by one day.

These are descriptions of the series, not tests.

The dependency graph has no edge from or to `MARKET-AHEAD`: the graph reads price and
level series, and this series has neither.

## 5. What drives it

Nothing in the markets moves the series. NYSE sets its holidays and early closes by rule
and publishes them years ahead (https://www.nyse.com/markets/hours-calendars). The expiry
rule and the period ends follow from the sessions. Ad hoc closures follow events such as
storms, the attacks of 11 September 2001 and national days of mourning (section 3).

The project reads the series for the calendar effects that it lets a rule time. Three
sources in the open literature issues bear on it:

- Ariel (1990), "High stock returns before holidays: existence and evidence on possible
  causes", *The Journal of Finance* 45(5). The day before a market holiday earned many times
  the average day's return. Literature issue #1373.
- Lakonishok and Smidt (1988), "Are Seasonal Anomalies Real? A Ninety-Year Perspective",
  *The Review of Financial Studies* 1(4). It tests the turn of the month, the turn of the
  year and the days before holidays. Its data is the Dow Jones Industrial Average from 1897
  to 1986.
  Literature issue #1313.
- McConnell and Xu (2008), "Equity Returns at the Turn of the Month", *Financial Analysts
  Journal* 64(2). The US equity return was mostly in the four days from the last day of the
  month. Literature issue #1314.

`docs/literature/` reviews none of the three yet. The issues give the citations from memory,
and ask the review to check them.

## 6. What the project knows

One strategy reads this series:

- `tlt-payroll-week-trend`: `TLT` with the sign of its 41-day trend in the week up to the
  first Friday, the usual payroll day. It finds the week as `expiry` from 11 to 15 weekdays
  away. Rejected. Sharpe ratio +0.21 and +3.1% a year against bills' +1.8% from 2002 to 2026,
  with a deflated Sharpe ratio of 0.003. In its write-up, 36 of 298 payroll releases came
  on the second Friday, a week after its window. The calendar has no payroll schedule known
  in advance.

Seven turn-of-month strategies time the month end with the rule language's `month_end`
operator, not with this series: `equity-turn-of-month`, `equity-etf-overnight-turn-of-month`,
`treasury-month-end`, `treasury-month-end-tlt`, `fx-month-end-equity-hedge`,
`crypto-turn-of-month` and `crypto-turn-of-month-bito`. All seven are rejected. In the 11
months of section 4 their window is one day off the last session.

The sibling series `market.ahead2` times `btc-expiry-week`, rejected. No earlier draw chose
`MARKET-AHEAD` for research. No portfolio reads it.

## 7. This quarter

### The quarter's news

The series had six events from 1 October to 10 December 2026, each on the day that NYSE's
calendar gave (https://www.nyse.com/markets/hours-calendars):

| Day | Event |
|---|---|
| 2026-10-16 | monthly expiry |
| 2026-10-30 | month end |
| 2026-11-20 | monthly expiry |
| 2026-11-26 | holiday, Thanksgiving |
| 2026-11-27 | early close, 1:00 p.m. ET |
| 2026-11-30 | month end |

The days come from the stored series. Each was known from 1 January 2025, so no news in the
quarter moved the series. NYSE had no ad hoc closure in the quarter.

Sentiment: not applicable. `gdelt` has no series for this ticker.

### Ahead

To the end of 2027Q1 the series counts down to these days. The library and NYSE's page
agree on each closure and early close (https://www.nyse.com/markets/hours-calendars):

| Day | Event |
|---|---|
| 2026-12-18 | quarterly expiry |
| 2026-12-24 | early close, 1:00 p.m. ET |
| 2026-12-25 | holiday, Christmas |
| 2026-12-31 | month, quarter and year end |
| 2027-01-01 | holiday, New Year's Day |
| 2027-01-15 | monthly expiry |
| 2027-01-18 | holiday, Martin Luther King Jr. Day |
| 2027-01-29 | month end |
| 2027-02-15 | holiday, Washington's Birthday |
| 2027-02-19 | monthly expiry |
| 2027-02-26 | month end |
| 2027-03-19 | quarterly expiry |
| 2027-03-26 | holiday, Good Friday |
| 2027-03-31 | month and quarter end |

The UK tax year ends at 00:00 London time on 6 April 2027. On 1 January 2027 the series
learns the days of 2028 that the rules give, such as the early close on 3 July 2028. An ad
hoc closure in the quarter would not show in the countdown until the day after it.

## 8. Ideas

- **Days before a holiday.** Hold `SPY` over the last session before each NYSE holiday, else
  bills. The rule finds that session as `holiday` equal to 1. Source: Ariel (1990), #1373.
  The review must give the paper's sample end. Test it after that sample end, net of costs.
  Refuted if `SPY`'s mean excess return over bills in those sessions is not above the other
  sessions' mean. Also refuted if the deflated Sharpe ratio fails. data_through: 2026-12-10.
- **The turn of the month on sessions.** Rerun `equity-turn-of-month` as a new trial in its
  family, with its window found from `market.ahead`'s `month_end` in place of the `month_end`
  operator. Only the 11 months of section 4 change, so the result will be close to the
  original's. The test is whether the operator's one-day error matters. Source: McConnell
  and Xu (2008), #1314. Refuted if the result is not better than the recorded one.
  data_through: 2026-12-10.
- **The end of the year.** Hold `SPY` over the last session of the year and the first four
  of the next, found from `year_end` and `holiday`, else bills. Source: Lakonishok and Smidt
  (1988), #1313, sample end 1986. Test it from 1993, `SPY`'s first year, which is after the
  sample. Only about 33 year ends fall in the test, so say so with the result. Refuted if the
  mean excess return over bills in the window is not above the other days'. data_through:
  2026-12-10.
