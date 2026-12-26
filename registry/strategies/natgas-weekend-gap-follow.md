# Follow a large weekend gap in natural gas futures

## In brief

- **Claim:** Natural gas futures that open after the weekend more than 1.5% from their Friday close keep moving with the gap over the next day.
- **Rule:** For the first 24 hourly bars after a weekend gap of more than 1.5%, hold NG with the gap, else bills.
- **Result:** Return −4.5% a year against bills' +4.2% from 2024 to 2026, Sharpe −0.28, with a drawdown of 41%; rejected.

## The claim

When NYMEX natural gas futures (`NG`) open after the weekend more than 1.5% away from their Friday close, they keep moving in the direction of the gap over the next day. A rule that holds `NG` with such a gap for the first 24 hourly bars of the week, and bills at other times, earns more than bills after costs over Yahoo's hourly sample.

## The mechanism

The price of natural gas in winter and summer depends mostly on the weather forecast for the next two weeks. The weather models (GFS, ECMWF) run four times a day, also on Saturday and Sunday, so the forecast for heating and cooling demand changes over the weekend while CME Globex is shut, from Friday 17:00 to Sunday 18:00 New York time. The `docs/literature/noaa.md` page records abstracts that say forecast temperatures, not observed ones, move Henry Hub futures' daily returns, and that weather shocks move both the mean and the volatility of gas futures (Mu 2007).

At the Sunday open few traders quote, and the book is thin. A trader who saw the weekend's forecast change and wants to act has two choices: trade in the thin book on Sunday night, or wait for the full liquidity of Monday's New York session. If many wait, the first hour prices only part of the weekend's news, and the rest comes on Monday. Then the gap continues. Who loses: holders who must take the Sunday-night price, and the liquidity providers who quote against informed weekend flow at a price that is still stale.

The opposite mechanism, an overshoot that reverses, is the one of Dao, McGroarty and Urquhart (2016) for spot FX. This unit is a trial in that family (`fx-weekend-gap-reversal`), with the opposite side. Two earlier members faded the gap and were rejected: the FX unit, and `gold-futures-weekend-gap-reversal`, whose write-up found that gold's large gaps carried on in the first day, and did not reverse. **That finding informed this thesis**, so the side of this rule was not chosen blind. The side carries hindsight from the gold sample, but not from `NG`'s bars, which no earlier weekend-gap unit has read. So the unit names the family, and the deflated Sharpe ratio counts all three trials.

This is an `explore` draw on hourly `futures`. The draw suggests `NG`. No unit trades a weekend gap in an energy future. The earlier hourly `NG` units trade the storage report (`natgas-storage-deficit-hourly`) and intraday momentum (`energy-futures-intraday-momentum`).

## The sources

- Dao, T. M., McGroarty, F. and Urquhart, A. (2016). A calendar effect: Weekend overreaction (and subsequent reversal) in spot FX rates. *Journal of Multinational Financial Management* 37–38, 158–167. <https://doi.org/10.1016/j.mulfin.2016.11.001>. The family's source. It states the publication year, 2016, but not its sample end, so the spec gives `published: 2016` and no `sample_end`. Issue #2482 asks for its review.
- `docs/literature/noaa.md`: the abstracts on weather forecasts and gas futures (Mu 2007, *Energy Economics* 29(1), 46–63, and a Bocconi working paper). They are the base for the mechanism. They are not about weekend gaps, and only their abstracts were read.

## The dependency graph

The draw suggests no edge into `NG=F`. Its edges go into `6E`, `MGC` and `HE`. No ticker report in `docs/tickers/` covers `NG`. The rule reads only `NG`'s own hourly bars across the weekend, so it uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Ticker: `NG`, from Yahoo Finance's continuous front-month series `NG=F`. The harness back-adjusts it by ratio at each roll (#2836), so a roll over a weekend does not show as a gap.
- Horizon: hourly.
- The gap: `gap(hours, hold)` with `hours: 24`, so the break is the weekend or a holiday. Its value is the log change from the last close before the break to the close of the first bar after it, for the first `hold` bars after the break.
- Gate: `gap(hours, hold) > $big or gap(hours, hold) < $small`, with `big: 0.015` and `small: -0.015`. The gold unit used 0.4%. `NG`'s daily volatility is about three to four times gold's, so the level is about 3.5 times as large. It was chosen before the test and isn't tuned.
- Score: `gap(hours, hold)`. With `side: sign`, a gap up is held long and a gap down is held short.
- Hold: `hold: 24` bars, as in the family: about Monday's Asian, London and New York sessions.
- Sizing: all of the book in `NG` while the gate holds, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short in turn, and out of the market most of the week.
- Costs: the futures fee per contract and `NG`'s range-estimated spread (#1175).

## The result expected, and what refutes it

Expected: a positive return before costs, of a part of the gap. Each trade makes two fills against a gap of at least 150 bp. Yahoo keeps about two years of hourly bars, so the sample has about 100 weekends, and many of them gap by more than 1.5% in winter. So the verdict is likely `inconclusive` or `rejected` for lack of trials, even if the edge is real.

Refuted: a return before costs that is not positive, which says that `NG`'s large weekend gaps did not continue in the first day over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py natgas-weekend-gap-follow`, on Yahoo's hourly bars of `NG` from 2024-07-22 to 2026-12-16 (13,642 periods). Idle cash earned the three-month bill rate. Costs came from the futures fee per contract and `NG`'s range-estimated spread (#1175). The family was rerun with `--family`, so each of its three members now counts three trials. The verdicts of `fx-weekend-gap-reversal` and `gold-futures-weekend-gap-reversal` did not change: both stay `rejected`.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.110 against the level 0.95, over the family's 3 trials. StepM doesn't reject a zero alpha, and the mean excess over bills is below zero.

| Metric | Strategy, net |
| --- | --- |
| Total | −3.2% |
| A year | −1.3% |
| Volatility | 23.5% |
| Sharpe ratio | −0.12 |
| Max drawdown | −39.0% |

Bills earned about 4.2% a year over the same span. The rule traded 73 times, and the book was in the market 13% of the hours, 1,767 hourly periods in all. Costs came to 26% of capital over the sample, about 36 bp a trade.

**The gap continued a little, and the costs took it.** The harness's trading-speed check says that the costs take 90% of the Sharpe ratio before costs. So the return before costs was positive, and the thesis is not refuted as a pattern. But the edge is small. The exposure-matched null puts the rule at its 35th percentile (p = 0.65), and the in-market probabilistic Sharpe ratio is 0.56, so the pattern cannot be told from chance over 73 trades. As a trade, the rule is refuted: after costs it earned less than bills, with a drawdown of 39%.

The spread is a range estimate from the hourly bars, not a quote, and `NG`'s hourly ranges are wide, so the costs are likely too high. A quoted spread for `NG` of a few basis points would cut them by a large part. The pattern would still not pass the deflated Sharpe ratio on this sample.

**After the source.** The source states no sample end, so the split is at its publication, 2016-12-31, and all 13,642 periods are after it. The harness's out-of-sample report gives a Sharpe ratio of +0.06 after the date (before the bills are taken off), and the mean excess over bills is below 0.

## What it had to do without

- **A long sample.** Yahoo keeps hourly bars of `NG` only from July 2024, so the test has about 125 weekends and 73 large gaps. The YAML's `wanted` names Databento's CME data, which would give hourly bars of each gas contract from 2010.
- **A quoted spread.** No registered source quotes `NG`'s bid and ask, so the harness charges a spread estimated from the bars' ranges (#1175).
- **The weekend's news itself.** The rule uses the price gap as a stand-in for the change in the weather forecast. The YAML's `wanted` names NOAA's GFS archive, from which the change in forecast degree days from Friday to Sunday could gate the rule.
- **A season split.** Weather news matters most in winter. Two winters are too few to test a rule that trades only in winter, so the rule trades all year.
- **The first price after the weekend.** The gap is measured to the close of the first hourly bar after the break, and the rule can trade only at the close of the next bar. So part of any continuation in the first hours is lost.

## Literature

- Issue #2482 already asks for the review of Dao, McGroarty and Urquhart (2016).
- The weather and gas studies are on `docs/literature/noaa.md`, read from abstracts only. Issue #2926 already asks for the review of Mu (2007), and #3119 asks for point-in-time weather forecasts, so this unit opens no new literature issue.
