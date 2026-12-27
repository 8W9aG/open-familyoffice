# Time-series momentum, long only, on the dollar against the yen, timed by its excess return

A revision of `time-series-momentum-long-capped-trend`, from draw-1224032113 (a revise draw in the FX market at a monthly horizon). It is a new trial in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** The dollar against the yen, held only after a year of positive excess return, beats bills and beats holding the pair always.
- **Rule:** Each month, hold USDJPY long if its 252-day return plus its mean carry is positive, else bills.
- **Result:** Sharpe +0.52 against buy and hold's +0.38 from 2003 to 2026, with a drawdown of 14% against 33%; rejected.

## What failed in `time-series-momentum-long-capped-trend`

It holds those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose return over the last 252 weekday bars is above zero, weighted inverse to their volatility, each capped at a third. It is rejected. On its latest record (`backtests/time-series-momentum-long-capped-trend.json`) its deflated Sharpe ratio is 0.626 over the family's 35 trials, and its mean excess over the benchmark after costs and tax is negative.

Its currency part has two faults that this revision addresses:

- **The pair has no evidence behind it.** Its one currency pair is EURUSD. The four revisions on currencies held up to seven major pairs (`time-series-momentum-long-capped-fx`, `-fx-both`, `-fx-excess` and `time-series-momentum-fx-long-short`), and each had a Sharpe ratio below zero. They assumed that every major pair trends. Huang, Li, Wang and Zhou (2020) test 55 assets one by one, and only three show a positive and significant forecast out of sample. One is a currency pair: the dollar against the yen.
- **The signal leaves out the carry.** The parent times EURUSD on its spot return. A held pair also earns or pays its short-rate gap (#1081).

## The claim

The dollar against the yen, held only after a year in which its spot move plus its carry was above zero, earns more than dollar bills after costs and tax, and has a higher Sharpe ratio than holding the pair always.

## The mechanism

Moskowitz, Ooi and Pedersen tie the trend to slow reaction to news, and then overreaction. The yen has a reason to show it more than other majors. The gap between US and Japanese short rates moves in long cycles, and investors who borrow yen to hold dollars build their positions slowly while the gap pays. They leave when it stops paying or the yen rises. So a year of positive excess return marks a time when the carry trade is still being built, and a year of negative excess return marks its unwinding. The exit to bills should avoid part of a long rise in the yen, such as 2007 to 2011. The other side is hedgers who sell dollars forward whatever the trend, such as Japanese exporters.

This mechanism is an argument, not a measurement. The source tests the forecast, not its cause.

## The sources

- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`. Out of sample from 2000 to 2015, a forecast from the 12-month return has a positive R², significant at 10%, for 3 of 55 assets: two-year European and US bonds, and JPY/USD. Their data end in December 2015, and the paper was published in 2020. The backtest is split at the end of 2015.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, for the rule: the sign of the contract's own excess return over 12 months, held for one month.

**The evidence is weak, and the choice of pair has a selection bias.** With 55 tests at a level of 10%, chance alone gives about five significant results. The paper's own conclusion is that time-series momentum is mostly not there. So the yen can be a lucky draw among 55, and only the years after 2015 are a clean test.

**What was known before this test.** `yen-stress-trend-exit` holds USDJPY daily while its spot is above its level of 252 days before and the VIX is not in a stress spell. Its record has a Sharpe ratio of +0.23 against the pair's +0.25, and its write-up says that its trend exit helped before 2010 and cost money after. So the outlook for this trial is poor. It differs in three ways: the signal includes the carry, there is no VIX condition, and it trades monthly.

## What the dependency graph says

USDJPY has no ticker report. The thesis uses no graph edge: the rule reads only the pair's own price and its own carry.

## The exact rule

At the start of each month:

- The excess return is `return(price over weekdays, 252) + mean(carry, 252) / 100`. `carry` is the US short rate less the Japanese one, in percent a year, as known at each bar (#1415). `hundred: 100` puts it on the scale of the return.
- When the excess return is above zero, hold USDJPY long with the whole book. Otherwise hold dollar bills. A held pair earns or pays its carry, and the book's cash earns the bill rate (#1081).
- There is no cap. The parent's cap of a third kept a book of six assets from concentrating. In a book of one asset, it would only add bills.

The lookback and the signal are those of `time-series-momentum-long-capped-fx-excess`, and no other value was tried. `family: time-series-momentum`. Benchmark: buy and hold of USDJPY.

## The result expected, and what refutes it

Expected: a mean excess over bills above zero after costs and tax, a Sharpe ratio above that of USDJPY held always over the same span, and a shallower drawdown.

Refuted if the mean excess over bills after costs and tax is zero or less, or the net Sharpe ratio is at or below that of buy and hold.

## The result

The test: the harness, through `scripts/backtest.py`'s first pass, on Yahoo's closes from 2003-06-03 to 2026-12-23 (6,107 periods), with idle cash at the three-month bill rate, the pair's short-rate gap and costs, before UK tax. The record starts in 2003, because the filter reads a year of the carry too. Each member of the family was then simulated again as of its own record's time, and `scripts/rejudge.py` judged all of them over the new count of trials.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.447 against the level 0.95, over the family's 36 trials. StepM does not reject a zero alpha at a family-wise error of 10%. The monthly Sharpe ratio over bills is above the benchmark's by 0.026, with a one-sided p of 0.28, and the mean excess over the benchmark is −0.000012 a period. Judged alone, as one trial, the unit was a candidate. The label above counts the whole family.

| Metric | This trial, net | Buy and hold of USDJPY | Bills |
| --- | --- | --- | --- |
| Total | +231.2% | +214.3% | +52.4% |
| A year | +5.2% | +5.0% | +1.8% |
| Volatility | 7.0% | 9.8% | |
| Sharpe ratio | +0.52 | +0.38 | |
| Max drawdown | −13.7% | −33.3% | |

The book held the pair in 57.6% of periods. Costs came to 1.6% of capital and took 1% of the Sharpe ratio before costs.

**The thesis held on its own terms, and the evidence for it is weak.** The mean excess over bills was above zero, at 0.0125% a period. The Sharpe ratio was above that of buy and hold, and the drawdown was shallower. So neither refutation applies. But three facts limit what this shows:

- **Three long holdings made nearly all of the gain.** They ran from June 2005 to the start of 2008 (+29.2%), from November 2012 to March 2016 (+42.2%) and from June 2021 to July 2025 (+73.8%). A fourth, from November 2025 to the end, made +12.9%. The other 12 holdings lasted from one to eight months, and most lost money.
- **The gain over buy and hold came from one absence.** The pair fell 33.3% from July 2007 to October 2011, and the book held it in only one month from January 2008 to that low. In 2008 the book made +1.5% against −15.5%, and in 2010 it lost 2.5% against 12.3%.
- **Timing is not shown.** Random holdings with the same exposure did as well in about 10% of cases (null p 0.102), where the pool asks for 5%.

**After the source (2015-12-31).** The edge over the pair did not hold. Over the 2,857 periods after the end of the source's data, the record's Sharpe ratio is 0.78 against the benchmark's 0.86, and the mean excess is −0.008% a period. Before it, the ratios are 0.78 and 0.33. These ratios do not subtract the bill rate. With bills subtracted, from the record's daily series, they are about 0.46 against 0.59 after the date, and 0.56 against 0.19 before it. The book still beat bills after the date, by +5.6% a year against +2.4%. But the pair held always earned +7.5%. In 2018, 2019 and 2025 together, the book lost 5.4% while the pair earned 12.8%.

**Against the other currency trials of the family.** This is the first of the five with a Sharpe ratio above zero. The four earlier ones hold up to seven pairs, and range from −0.27 to −0.09 on their latest records. The pair was chosen from a published test and not from these records. But `yen-stress-trend-exit` had already shown that a trend rule on this pair earns more than bills, so the choice was not blind.

**The family's records.** The count rose from 35 to 36 trials. No other member's verdict changed: each one was rejected before and is still rejected.

## What it did without

- **The short side.** The book cannot hold the yen against the dollar, so it earned only bills in the pair's long fall. `time-series-momentum-fx-long-short` holds both sides over seven pairs. A version on this pair alone would be a further trial.
- **Forward rates.** The carry is the gap between monthly three-month interbank rates, as known at each bar, and not the forward discount that a trader gets.
- **The paper's own benchmark.** Huang, Li, Wang and Zhou compare the rule with the sign of the mean return since the sample began. The harness has no such benchmark, so buy and hold stands in for it.
- **The years before 2003.** The rule has no value until a year of the carry is known, so 1998, when the yen rose quickly, is not in the test.

## Literature issues opened

None. Both sources are reviewed already in `docs/literature/`.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +5.21% | +5.21% |
| Sharpe ratio, net | +0.518 | +0.518 |
| Maximum drawdown | -13.7% | -13.7% |
| Costs, of capital | 1.6% | 1.7% |
| Deflated Sharpe ratio | 0.370 | 0.367 |

The verdict does not change.
