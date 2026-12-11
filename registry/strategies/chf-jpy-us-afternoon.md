## The claim

A currency tends to weaken in its own country's trading hours, so the dollar falls in US hours. Against the Swiss franc and the Japanese yen, the cleanest US hours are the New York afternoon: Zurich and London have closed, and Tokyo hasn't opened. Hold CHFUSD and JPYUSD long, in equal shares, from 11:00 to 17:00 New York time, and hold bills the rest of the day. This earns more than holding the two pairs, after costs.

## The mechanism

Local investors and firms are net buyers of foreign currency in their own hours. US importers, funds and hedgers buy francs and yen in the New York afternoon, when they are the main traders left in the market. Swiss and Japanese dealers, who would take the other side at a better price in their own hours, are mostly away. That one-sided order flow pushes the dollar down in those hours, and the move isn't fully reversed overnight. Those who lose to the rule are US traders who buy foreign currency at the time of day their own market is open, without regard to the hour.

The euro version of this rule (`eurusd-us-hours`, `eurusd-us-hours-timed`, `euro-futures-us-hours`) was rejected, but before costs it earned a small positive return (+3.5% over the sample), and its window from 12:00 to 20:00 London time overlaps the European session. This unit asks whether the pattern is clearer for two currencies whose home sessions don't overlap the New York afternoon at all. It is a new family on new tickers, not a revision of the euro unit.

## The sources

- Breedon, F. and Ranaldo, A. (2013). Intraday patterns in FX returns and order flow. *Journal of Money, Credit and Banking* 45(5), 953–965. The source's sample end isn't stated in what this repo has read of it, so this thesis gives none. It was published in 2013. Literature issue #1176, still open, covers it. This run is unattended, so no new reading of the paper was done (#1528).
- `docs/literature/intraday-periodicity.md` and `docs/literature/fx-liquidity.md`, on intraday patterns and FX costs.

## What the dependency graph says

Neither CHFUSD nor JPYUSD has a report in `docs/tickers/`. The draw suggests five edges from the graph built on 2020-01-01. All are daily or monthly: FRED's DEXSZUS and the US three-month interbank rate lead CHFUSD, and gold futures (MGC=F) and Altria (MO) lead JPYUSD, at lags of two to four days or months. None says anything about the hour of the day. This rule uses none of them.

## The exact rule

- Tickers: `CHFUSD` and `JPYUSD`, Yahoo Finance's `CHFUSD=X` and `JPYUSD=X`, hourly bars.
- Horizon: hourly.
- Gate: `clock(America/New_York) >= $start and clock(America/New_York) < $end`, with `start: 10` and `end: 16`. The rule acts on the bars that start from 10:00 to 15:00, fills at each bar's close and holds to the next close. So it holds the pairs from 11:00 to 17:00 New York time, the six hours from about the European close to the New York 17:00 roll. The window is this thesis's choice, chosen before the test and not tuned.
- Sizing: equal shares, long only, in those hours, else bills.
- Benchmark: the default, 1/N of the two pairs bought and held.
- Source: `cite: Breedon and Ranaldo (2013)`, `published: 2013`.

Yahoo keeps hourly FX bars for about two years, so the sample is short (#1360). The draw's note says the same: too few to judge.

## The result expected, and what refutes it

Expected: a small positive mean return before costs in the held hours, with both pairs rising on average, and a Sharpe ratio above the two pairs' bought and held, after costs.

Refuted if the return before costs is at or below zero, or the mean excess over the benchmark after costs is at or below zero, or the deflated Sharpe ratio is below the harness's level. The rule opens and closes once a day, and the harness charges half the quoted spread (1 basis point for JPYUSD, 2 for CHFUSD) a fill. Two fills on each of about 260 days a year cost about 2.5 to 5% a year. A drift of that size in six hours a day is small against the pairs' volatility, so a short sample may not tell it from noise either way.
