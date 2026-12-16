# Follow a large weekend gap in natural gas futures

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
