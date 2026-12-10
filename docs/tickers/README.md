# Ticker research reports

Each registered ticker gets a quarterly research report in `docs/tickers/<TICKER>.md`, written by a `research` draw (`open-familyoffice draw`, #1706).

## Format

Start every report with YAML front matter between `---` lines:

```yaml
---
ticker: SPY
written: 2026-12-07T18:00:00Z
quarter: 2026Q4
data_through: 2026-12-04
driver: ""
summary: >-
  The bottom line in two or three sentences.
sources:
  - https://www.ssga.com/us/en/intermediary/etfs/spdr-sp-500-etf-trust-spy
---
```

Required fields:

- `ticker`: the ticker's id, matching the file name `<TICKER>.md`.
- `written`: UTC timestamp (ISO 8601 with time zone) when the agent wrote the report.
- `quarter`: calendar quarter of `written` in UTC (`YYYYQ1` to `YYYYQ4`).
- `data_through`: ISO 8601 date of the last bar read in the report.
- `sources`: non-empty list of URLs or citations used in the report.
- `summary`: the report's bottom line in two or three sentences. The ticker's page shows it in a card at the top (#2433), beside the strategies' verdicts from `backtests/`, so the summary doesn't count them.

Optional fields:

- `driver`: model identifier (`<provider>/<model>`) when written by another provider, or empty for Claude.

## Sections

Use these seven headings in order so reports compare across tickers:

1. `## 1. What it is`
2. `## 2. The data`
3. `## 3. How it behaves`
4. `## 4. What drives it`
5. `## 5. What the project knows`
6. `## 6. This quarter`
7. `## 7. Ideas`

The ticker's page adds a contents list of these sections and numbers the sources at its foot. Under the heading of section 3 it draws the ticker's whole history from the store. A tradable ticker shows the growth of 1 in total return. A series that is not tradable shows its level. A level shows only when the dataset's `publish` is `raw`. It links each `#<number>` to its issue, and each registered unit's id in backticks to the unit's page.

Write one current account: don't patch a dated note such as `**Note, 2026-12-09:**` into the text. Rewrite what changed, and git keeps the history. `reports.problems` checks the summary, the headings and the dated notes, and the tests run it on every report.

For untradable series (such as FRED or EIA series), section 1 covers construction, revisions, and release calendar. Section 6 covers upcoming release dates.

## Staleness and hindsight

A report becomes stale once the current calendar quarter (UTC) is later than its `quarter`. A research draw then assigns an agent to renew it.

The numbers block (`scripts/ticker_profile.py`) is descriptive, not a hypothesis test. Never claim an edge in a report. Every idea in section 7 records `data_through`. A strategy built from a report idea counts as a trial in its family and uses `data_through` as its after-source split.
