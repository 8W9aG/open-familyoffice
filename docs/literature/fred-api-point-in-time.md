# The FRED API, and Reading FRED Point in Time

**Citation.** Federal Reserve Bank of St. Louis. *FRED® API* documentation, at [fred.stlouisfed.org/docs/api/fred](https://fred.stlouisfed.org/docs/api/fred/). The pages read: `series_observations`, `realtime_period`, `fred_vs_alfred`, `series_vintagedates`, `series_release`, `release_dates`, `series`, `errors` and the [terms of use](https://fred.stlouisfed.org/docs/api/terms_of_use.html). Also ALFRED's help page on [downloading data](https://alfred.stlouisfed.org/help/downloaddata), and the FRED blog post ["ALFRED at 15"](https://fred.stlouisfed.org/blog/2021/04/alfred-at-15-archiving-fred-data-since-2006/) (2021). The pages carry no version or date. This is documentation, not a study, so it has no data, method or funding to state.

**Status.** **Used.** The hourly tick calls `fred/series/observations` through `open_familyoffice/data/markets/fetchers.py` `fred()`. The review finds that the fetcher reads FRED's latest vintage, and dates each value by its period, not its release. #295 fixes that.

**Read.** Read on 2026-11-27 through a subagent, from the live pages. Its fetch tool returns quotes of at most 125 characters, so it read each page in several passes. It read the parameter tables of `series_observations`, `series_vintagedates` and `release_dates` in full. It read `realtime_period` almost sentence by sentence. It read `series_release`, `series`, the terms and the rate-limit page in the parts that matter here. I checked the fetcher's code myself.

## Summary

**Claim.** One API serves FRED and ALFRED. By default it returns "what information about the past is available today". Its real-time parameters return a series as it was known at any date in the past.

**Method.** The documented parameters of `fred/series/observations`, and their defaults:

- `realtime_start` and `realtime_end`: "default: today's date". The period is closed at both ends. `1776-07-04` to `9999-12-31` asks for all of history.
- `output_type`: 1 gives observations by real-time period, the default. 2 gives them by vintage date, all of them, and 3 only the new and revised ones. 4 gives the initial release only.
- `vintage_dates`: dates in history, to download data "as it existed on these specified dates".
- `units`, `frequency` and `aggregation_method`: transforms done on the server, such as percent change or a lower frequency.
- `limit`: up to 100,000 observations per request. The number of vintages per query is limited too, to 2,000 for JSON.

The other endpoints:

- `series/vintagedates` lists "the dates in history when a series' data values were revised or new data values were released". Its real-time window defaults to all of history.
- `release/dates` gives a release's dates.
- `series` gives the metadata: units, frequency, seasonal adjustment, notes, and `last_updated` with a time of day.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| `series/observations`, by default | real-time period | today to today |
| The same | observations per request | up to 100,000 |
| Vintages per query, JSON, most series | limit | 2,000 |
| Rate limit (`errors`) | requests a minute before an HTTP 429 | 120 |
| Release dates (`release/dates`) | time of day | none: dates only |
| Earliest vintage in ALFRED (its download pages) | PAYEMS, CPIAUCSL, GDP | 1955-05-06, 1972-07-21, 1991-12-04 |

The docs warn that "release dates are published by data sources and do not necessarily represent when data will be available". The terms say that some series "may be owned by third parties and subject to copyright restrictions". They add: "Copyrighted series contain the word 'Copyright' in their notes". An application must show the notice "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis."

## Where the claims go beyond the evidence

**Dates, not times.** Every real-time and release field is a date. A value released at 8:30 a.m. and one released after the close share a date. A user needs a rule for when on that day a value counts as known.

**Release dates are scheduled, not observed.** The docs say themselves that a release date may not be when the data was available. A vintage's `realtime_start` is when ALFRED recorded the value, which is the better date.

**ALFRED's history is uneven.** The blog says vintages accumulate "only after these data are initially added to FRED", except where earlier ones were filled in. So a series added recently has no point-in-time history before that. GDP's vintages start in 1991, PAYEMS's in 1955.

**The output types are named, not defined.** `series_observations` lists the four types. Only ALFRED's help page says what each returns. The docs also don't say whether type 4 needs the wide real-time window. A test should settle it.

**Credit.** The docs state the defaults plainly, including that the default is today's vintage. They warn about release dates, and they mark copyrighted series.

## Use in this repo

**The fetcher reads today's vintage, dated by period (#295).** `fred()` sends `series_id`, `api_key`, `file_type` and `observation_start`, and nothing else.

- **Every value is the latest revision.** GDP, payrolls and CPI as revised months or years later replace their first releases. A backtest on them uses data no one had.
- **Each bar is dated at its period's start,** as `{date}T00:00:00+00:00`. So January's CPI looks known on 1 January, weeks before its release in February.
- **The first pull back-fills all of history at once.** The store's `seen_at` is right for values the tick later sees arrive. But the back-filled history has `seen_at` = the time of the first pull, and nothing stops a backtest from reading bars by their `time`.

#295 asks for the full real-time window, keeps every vintage with its window, and dates each value from the day after its `realtime_start`.

**The registry overstates the point-in-time history.** `registry/datasets/fred.yaml` says ALFRED "keeps each series as it was first published, so a backtest can read it point in time". That is true of ALFRED, but the fetcher doesn't use it. #295 changes the description with the fix.

**Daily market series need a known-at rule too.** Rates, spreads and VIX are rarely revised, but they are dated without a time. A conservative rule is to treat a value as known from the next day's open. The verdict's look-ahead oracle (#12) can test that the harness applies it.

**Transforms belong in the project.** `units` and `frequency` change values on the server, and their treatment of an incomplete period isn't documented. The fetcher should take raw values (`units=lin`, no `frequency`) and do any transform in one place in the project.

**The site's terms (#296).** Pages that show FRED data, or results derived from it, need FRED's notice and a link to its terms. A series whose notes say "Copyright" needs its owner's permission before the site shows it. The fetcher still pulls it, because the store is private and for internal use only.

**Limits.** At 120 requests a minute, an hourly tick of a few dozen series is far below the limit. A first pull with the full real-time window returns many rows per observation, but 100,000 rows per request covers most series. The 2,000-vintage limit per JSON query matters only for series revised very often.
