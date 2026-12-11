# Volatility-managed spot crypto, measured and rebalanced hourly

## In brief

- **Claim:** Measured on a week of hourly bars, a volatility target keeps a Bitcoin and Ether book nearer to 40% and beats the quarterly rule.
- **Rule:** Each hour, hold BTC-USD and ETH-USD by inverse 168-hour volatility, scaled down to 40% volatility, keeping a position within 25% of its target, else bills.
- **Result:** Sharpe +0.78 and +29.9% a year, against bills' +2.2% a year, from 2015 to 2026, with a drawdown of 73%; rejected.

## The claim

If the volatility estimate comes from the last week of hourly bars, and not from 90 daily bars, the volatility-managed book of Bitcoin and Ether stays nearer to its 40% target. Its drawdown is then smaller, and its Sharpe ratio is above `crypto-vol-managed`'s.

## The mechanism

Moreira and Muir (2017) scale a factor by the inverse of its recent variance. The gain comes from this: variance persists and is predictable, and the return does not rise with it. The estimate that predicts next week's variance best is a recent one from many observations. A week of hourly returns has 168 observations. 90 daily returns have 90, and most of them are months old.

`crypto-vol-managed` measures 90 days of volatility once a quarter. Its realised volatility was 53.3% a year against its target of 40%, and its drawdown was 69%. So the quarterly scale was late: crypto's volatility changes within a quarter. An hourly estimate sees a volatility spike in hours, and cuts the book before most of it.

Who loses: holders with a fixed position, who keep their full size through each volatility spike, and who take the large losses that come in those spikes.

The risk is the cost. Each hourly unit in the registry so far lost from its fees (`crypto-efficiency-trend-hourly`, `crypto-funding-hour` and others). An hourly target moves each hour. So the rule keeps a held position while its target is within 25% of it (`buffer`, #1429), and trades only when the volatility moves by more than that.

## The sources

- Moreira and Muir (2017), "Volatility-managed portfolios", *Journal of Finance* 72(4). `docs/literature/volatility-managed-portfolios.md` reviews it. Its sample ends in 2015, and it was published in 2017. The backtest is split at the sample end.
- Patton (2011), `docs/literature/patton-volatility-forecast-comparison.md`: an estimate from more intraday intervals is a less noisy proxy of the true variance. That is the reason to use hourly bars.
- `crypto-vol-managed`'s run and write-up, and `crypto-vol-managed-trend`'s.

**Hindsight.** I read the records of `crypto-vol-managed` and `crypto-vol-managed-trend`, and of the hourly crypto units, before I wrote this. This is the third trial in the `crypto-vol-managed` family, and the spec names that family.

## The exact rule

`crypto-vol-managed`'s rule, with a shorter window on hourly bars, and a buffer.

- **Data:** Coinbase Exchange's hourly bars of BTC-USD and ETH-USD.
- **When it acts:** each hour.
- **Weights:** the two coins, weighted by the inverse of the volatility of their hourly returns over the last 168 bars (one week).
- **Volatility target:** scale the book down to 40% a year, on the same 168 bars, never up. The rest is in bills.
- **Buffer:** keep a held position while its target is within 25% of its drifted weight.
- **Parameters:** `vol_window: 168`, `target_vol: 0.40`, `buffer: 0.25`. The target is the family's. The window is one week, and the buffer is the value that `har-vol-managed-open` uses. Neither is tuned. This is the one trial of this rule.
- **Family:** `crypto-vol-managed`. **Benchmark:** `cash`, as for `crypto-vol-managed`, so that the records compare.

## The result expected, and what refutes it

Expected: a realised volatility nearer to 40% than `crypto-vol-managed`'s 53.3%, a drawdown under 60%, and a net Sharpe ratio above `crypto-vol-managed`'s +1.07 over the same span.

Refuted if the net Sharpe ratio is not above `crypto-vol-managed`'s, or if the drawdown is not smaller. A pass against bills alone doesn't support the claim, because any rule that held these two coins over this span beat bills.

## The harness had to be fixed first

The first run gave a realised volatility of 68.5% against the 40% target, and a mean gross exposure of 95%. So the scale almost never cut the book. The cause was in the harness, not in the rule. `sizing/weights._volatility` annualised with `bartime.PER_YEAR`, which counts a weekday session: 1,764 hourly bars or 252 daily bars a year. BTC-USD and ETH-USD trade every day, 8,760 hours a year. So a volatility target read their volatility 2.2 times too low on hourly bars, and 1.2 times too low on daily bars.

#2401 fixed this before the test, as `choose-next-experiment` asks, and merged on 2026-12-09. A series with Saturday bars now counts 365 days a year. The thesis and the spec did not change. The six crypto units with a volatility target ran again in #2401, and no verdict changed. `crypto-vol-managed`'s realised volatility fell from 53.3% to 46.6%, its drawdown from 69% to 61%, and its Sharpe ratio rose from +1.07 to +1.10. The figures for `crypto-vol-managed` in the thesis above are from before the fix.

## The result

The test: `scripts/backtest.py crypto-vol-managed-hourly --family`, on Coinbase Exchange's hourly BTC-USD and ETH-USD from 2015-01-08 to 2026-12-09 (104,486 hourly periods), with idle cash at the three-month bill rate, the coinbase-advanced-us fees, range-estimated spreads and UK tax. The run also renewed the records of `crypto-vol-managed` and `crypto-vol-managed-trend`, now with 3 trials in the family. Their verdicts don't change.

**The thesis is refuted.** The Sharpe ratio is +0.78, against `crypto-vol-managed`'s +1.10. The drawdown is 73%, not under 60% and not smaller than 61%. The realised volatility is 48.8%, against 46.6%: not nearer to 40%.

**Verdict label: paper trade.** The label is against bills, and the thesis said before the test that a pass against bills doesn't support the claim. The deflated Sharpe ratio is 0.991 against the level 0.95, over 3 trials, and StepM rejects a zero alpha. Its mean excess over BTC-USD a period is below zero (the competitor warning).

| Metric | This revision, net | `crypto-vol-managed`, net |
| --- | --- | --- |
| Span | 2015-01-08 to 2026-12-09, hourly | 2016-01-02 to 2026-12-08, daily |
| A year | +33.8% | +53.2% |
| Volatility | 48.8% | 46.6% |
| Sharpe ratio | +0.78 | +1.10 |
| Sortino ratio | +1.22 | +1.64 |
| Max drawdown | −73.4% | −61.0% |
| Deflated Sharpe ratio | 0.991 | 0.999 |
| Mean gross exposure | 72.3% | 66.3% |
| Costs, as the record gives them | 21.88 | 7.73 |
| Mean excess a period over buy and hold at the same exposure | −0.000012 | +0.000098 |

**After the source.** The record splits at Moreira and Muir's sample end, 2015-12-31. The Sharpe ratio is about the same before and after it (the record's `out of sample`). Almost all of the span is after the source, so the split adds little here.

**What the years show.** Each year's return and realised volatility, from the two records' series:

| Year | Hourly: return, volatility | Quarterly: return, volatility |
| --- | --- | --- |
| 2016 | +42.0%, 34.7% | +61.5%, 33.7% |
| 2017 | +1099.4%, 93.6% | +1163.6%, 72.1% |
| 2018 | −64.2%, 44.4% | −47.8%, 41.3% |
| 2019 | +19.3%, 44.0% | +57.5%, 43.3% |
| 2020 | +223.7%, 44.0% | +173.5%, 54.7% |
| 2021 | +64.6%, 43.4% | +101.6%, 50.5% |
| 2022 | −52.3%, 42.7% | −38.1%, 37.8% |
| 2023 | +88.9%, 37.6% | +90.5%, 36.1% |
| 2024 | +31.8%, 43.2% | +75.0%, 43.9% |
| 2025 | −9.5%, 41.1% | −12.7%, 41.2% |
| 2026 | −42.0%, 40.6% | −36.5%, 42.9% |

Outside 2017, the hourly book held its volatility in a narrower band, 37.6% to 44.4%, than the quarterly book, 33.7% to 54.7%. So the first half of the mechanism held: the hourly estimate controls risk more tightly. 2017 is the exception, at 93.6%. Its hourly bars are thin and jumpy: the data-quality check finds 171 suspect moves in BTC-USD's hourly bars, and a week of hourly bars does not see a jump before it happens. The volatility of the hourly book's daily returns is 45.4%, so part of the 48.8% is noise between hours.

The second half failed: tighter risk did not pay. The hourly book earned less in nine of the eleven years that both cover, 2016 to 2026. It lost most against the quarterly book in 2019, 2021 and 2024, three rising years. A cut after each volatility spike sold part of those rallies, which the quarterly book held through. Its net excess over buy and hold at the same exposure is below zero: after costs, the timing of its exposure lost money. Its costs are about three times the quarterly book's, and they take 18% of its Sharpe ratio before costs (the trading-speed check). The 25% buffer kept the cost within Carver's limit, but did not make it small.

## The record, renewed (2026-12-09)

The paper's rerun (#2404) renewed the record from another copy of the hourly bars. Two hours changed. In the first record, BTC-USD's bars of 2017-03-01 at 00:00 and 01:00 returned +79.4% and −17.0%, a bad tick that the rule sold into. In the rerun they return −4.2% and +4.4%. The verdict and the Sharpe ratio, +0.78, don't change. The yearly return falls from +33.8% to +30.2%, the volatility from 48.8% to 42.8%, and the deflated Sharpe ratio from 0.991 to 0.984. The 93.6% volatility of 2017 in the table above came from the tick: on the rerun it is 45.0%. #2414 holds the cause. The paper, [`papers/crypto-vol-managed-hourly`](../../papers/crypto-vol-managed-hourly/README.md), compares the rule with its parent on the days that both cover.

## The record, renewed (2026-12-11)

The family gained a seventh trial, `crypto-vol-managed-altcoins-hourly`, the same rule on XRP-USD and XLM-USD, which earned a Sharpe ratio of −0.04. The family's run renewed this record. The deflated Sharpe ratio fell from 0.964 over 6 trials to 0.764 over 7, below the level 0.95, so the verdict changes from paper trade to rejected. The rule and its Sharpe ratio, +0.78, don't change.

## What it had to do without

- **Real spreads and fees.** The spreads are estimated from each bar's range, and the fees are Coinbase's Intro tier, 0.5% maker and 0.9% taker. A trader at a higher tier, or with the real quoted spread, pays less. Lower costs would narrow the gap. They would not explain 2018 or 2022, where the hourly book lost more in falling years.
- **Clean hourly bars before 2018.** The early hourly bars have runs of equal closes and suspect moves. They inflate the volatility estimate in 2017.

## Literature issues

None opened. Moreira and Muir (2017) and Patton (2011) are reviewed in `docs/literature/`.
