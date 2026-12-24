# Gold held beside stocks at equal risk, every day

Draw `draw-1224041627`: a revise draw for a daily strategy in the commodities market, of `gold-vix-safe-haven-spy-rotation`. This thesis is committed before any test.

## In brief

- **Claim:** A stock holder who always keeps gold beside stocks, at equal risk, beats holding stocks alone.
- **Rule:** Hold SPY and GLD every day, each weighted by the inverse of its volatility over the last 252 days.
- **Result:** Sharpe +0.60 against SPY's +0.52 from 1994 to 2026, with a drawdown of 48% against 55%; rejected.

## The claim

Gold helps a stock holder as a permanent holding, not as a shelter to run to. A book that holds `SPY` and `GLD` every day, each weighted by the inverse of its volatility over the last 252 trading days, earns a higher Sharpe ratio than `SPY` bought and held, with a smaller maximum drawdown.

## Why this revision

The family `gold-vix-safe-haven` has six trials, and all six are rejected. `gold-vix-safe-haven-spy-rotation` is the trial revised here. It moved the whole book from `SPY` into `GLD` for 15 trading days after a VIX spike. Its write-up names what failed:

- **The switch missed the rebound.** The rule stayed in gold for 15 days after each spike, while stocks recovered quickly from many VIX peaks.
- **The book held one asset at a time.** Its volatility, 16.4%, was almost `SPY`'s 16.8%. So it paid for gold's risk and stocks' risk in turn, and never got the lower risk of holding both.
- **Gold did shelter the book** in 2008 and in March 2020.

The later trials of the family found that equity stress does not time gold, and that gold's own co-movement with stocks does not time it either. So this revision drops the timing, not only the trigger. There is no VIX, no window after a shock and no switch. It keeps the two tickers, the benchmark and the 252-day window of the trial that it revises.

**The hindsight in this choice must be stated.** The full-sample numbers of both tickers are known from the earlier records: Sharpe ratios of about 0.5 each, and a correlation of 0.075. With two assets of equal Sharpe ratio S and correlation ρ, equal risk gives S × √(2 / (1 + ρ)), which is about 0.7 here. So a Sharpe ratio above `SPY`'s on this sample is close to arithmetic, not a forecast. `registry/portfolios/equities-gold-weekly-vix-regime.md` also reports that a fixed mix of an equity sleeve and a gold sleeve beat a switch between them. What the test adds is the size of the gain after costs and tax with weights known at the time, whether it clears a deflated Sharpe ratio over the family's seven trials, and whether it is steady over sub-periods. A pass here is weaker evidence than a pass by a rule chosen without these numbers.

## The mechanism

- **Diversification.** Stocks are a claim on company profits. Gold pays no income, and its price moves with real yields, the dollar and the demand for safety. The two have different drivers, so their risks partly cancel. The gain needs gold to have a positive return over bills and a low correlation with stocks. It does not need gold to rise in a crash.
- **Equal risk.** The weights are 1/σ, so neither asset decides the book's result. For two assets, equal risk contribution is exactly inverse volatility, whatever the correlation (Maillard, Roncalli and Teïletche 2010, `docs/literature/equal-risk-contribution.md`). When stock volatility rises more than gold's, the weight moves slowly towards gold.
- **Who is on the other side.** Investors who judge gold alone see an asset with no income and deep drawdowns, and hold little of it. They give up the diversification. This is a reward for bearing gold's own risk, not a gain from another trader's mistake, so it can be absent for a decade, as from 2011 to 2015.

Against it: gold rose about 9.6% a year in this sample, near stocks' return. If gold's return over bills is zero in future, as some hold for the long run, the sleeve lowers risk but also lowers the return, and the Sharpe ratio gains little or falls.

## The sources

- Baur, D. G. and Lucey, B. M. (2010). Is gold a hedge or a safe haven? An analysis of stocks, bonds and gold. *The Financial Review* 45(2), 217–229. <https://doi.org/10.1111/j.1540-6288.2010.00244.x>. It defines a hedge as an asset that is uncorrelated or negatively correlated with stocks on average. This trial rests on that role. The working paper (IIIS Discussion Paper No. 198, December 2006) was read for `gold-out-after-stock-shock`, whose write-up gives its sample: 1995-11-30 to 2005-11-30. The sample end used is 2005-11-30, and the publication date used is 2010. The paper tests correlations. It does not test this portfolio. #1079 asks for a full review.
- Maillard, S., Roncalli, T. and Teïletche, J. (2010). The Properties of Equally Weighted Risk Contribution Portfolios. Its review is `docs/literature/equal-risk-contribution.md`. It gives the weights, and its backtests also use one year of daily returns.
- No web source was read for this trial: it is an unattended run.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. The thesis uses no graph edge. The rule forecasts no return. The report's correlation with `SPY`, 0.075, agrees with the hedge role.

## The exact rule

- Tickers: `GLD` (SPDR Gold Shares) and `SPY` (SPDR S&P 500), from Yahoo Finance. Both are always held.
- Horizon: `daily`.
- Parameters: `window: 252`. This is the trailing window of the trial that it revises, and it is not tuned.
- Signal (`score`): `price`, which the weights do not read.
- Sizing: `weights: inverse_volatility` over `window`, `side: long`. The weights sum to 1. There is no leverage, no cap and no volatility target.
- Timing: the rule acts on day d with the closes up to day d − 1, and fills at day d's close.
- Benchmark: `SPY` bought and held.
- `family: gold-vix-safe-haven`, and `source` with `sample_end: 2005-11-30` and `published: 2010`.

## The result expected, and what refutes it

Expected: a mean weight near 50% in each ticker, a net Sharpe ratio of about 0.65 to 0.7 against `SPY`'s 0.5, a volatility near 13%, and a maximum drawdown well below `SPY`'s 52%.

Refuted if the net Sharpe ratio is not above `SPY` bought and held, if the maximum drawdown is not smaller, or if the deflated Sharpe ratio fails the 0.95 level over the family's seven trials. The edge is refuted after the source if the Sharpe ratio after 2005-11-30 is not above `SPY`'s.

Two more readings are fixed now, before the test. The Sharpe ratio is compared with `SPY`'s in each of three spans: to the end of 2012, 2013 to 2019, and from 2020. The gain is called steady only if it is above `SPY`'s in all three. I expect it to fail in 2013 to 2019, when gold fell and stocks rose. And the result is compared with the equal-weight mix of the two tickers, which the harness may report as 1/N. If inverse volatility does not beat it, the gain is from holding gold, not from the risk weights.

## The result

The test: `scripts/backtest.py gold-beside-stocks-equal-risk`, on Yahoo Finance daily `GLD` and `SPY` bars from 1994-01-31 to 2026-12-23 (8,280 periods). Fills pay IBKR US stock costs. The verdict's excess check also takes UK tax. Then the six earlier trials were rerun, so that each record counts the family's seven trials.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.917 against the level 0.95, over 7 trials. StepM does not reject zero alpha at a 10% family-wise error rate. After costs and tax, the monthly Sharpe ratio over the bills is 0.016 below `SPY`'s (one-sided p 0.67).

| Metric, after costs and before tax | This trial | Buy and hold (`SPY`) |
| --- | --- | --- |
| Total | +2,629.9% | +2,409.6% |
| A year | +10.6% | +10.3% |
| Volatility | 15.2% | 18.8% |
| Sharpe ratio | +0.60 | +0.52 |
| Sortino ratio | +0.85 | +0.74 |
| Max drawdown | −47.8% | −55.4% |

**Eleven years of the test hold no gold.** The thesis did not foresee this. `SPY` has bars from 1993, and `GLD` starts in November 2004 and needs 252 bars for its volatility. The rule has no condition that waits for `GLD`. So until 2005-11-18 the book is 100% `SPY`, and equals the benchmark. Those 2,975 periods are 36% of the record. They dilute the gain, and the 48% drawdown is `SPY`'s own, from 2000 to 2002. The rule was committed without a start condition, so the recorded trial stays as it was run. A new start date, chosen after this result, would be another trial.

**The span that holds both.** From 2005-11-21 to 2026-12-23 (5,305 periods), before tax, from the record's own series:

| Span | This trial's Sharpe ratio | `SPY`'s | This trial's drawdown | `SPY`'s |
| --- | --- | --- | --- | --- |
| All of it | +0.71 | +0.52 | −33.3% | −55.4% |
| To the end of 2012 | +0.64 | +0.20 | −33.3% | −55.4% |
| 2013 to 2019 | +0.74 | +1.04 | −10.9% | −19.5% |
| From 2020 | +0.81 | +0.60 | −19.0% | −33.8% |

The mean weight in `GLD` was 49%, between 29% and 66%. The gap of 0.18 has a 95% interval of −0.12 to +0.47, from a circular block bootstrap with blocks of 21 days. So 21 years do not separate it from zero. The gain is not steady, by the test fixed in the thesis: it fails in 2013 to 2019, as expected.

**Tax takes the gain.** The rebalance turns over 0.4% of the book a day, about once a year, so it sells winners and realises gains each year. `SPY` bought and held defers them. Over the span that holds both, UK tax costs this trial 2.8% a year against 0.3% for `SPY`. The Sharpe ratio after tax is +0.47 against `SPY`'s +0.50, so the ranking reverses. Trading costs are not the problem: they take 1% of the Sharpe ratio.

**The risk weights add little.** Over the same span, before costs and tax, inverse volatility had a Sharpe ratio of +0.73, and an equal split rebalanced daily had +0.70. The equal split was slightly better up to 2012. So nearly all of the gain is from holding gold, not from the weights.

**In the crises.** From the peak of 2007-10-09 to the trough of 2009-03-09, the book lost 23.1% against `SPY`'s 55.4%. From 2020-02-19 to 2020-03-23 it lost 17.2% against 33.8%. In 2022 it lost 8.9% against 18.4%. The trial that it revises lost less in the first two, because it was wholly in gold, and more in 2022.

**After the source.** Over the 5,298 periods after 2005-11-30, the Sharpe ratio was +0.87 against `SPY`'s +0.68, by the harness's split, which does not subtract the bills. The mean excess was −0.002% a period, so the harness warns that the edge was absent. The lower risk was there after the source, and a higher mean return was not.

**Did the thesis hold? Only before tax, and not to the project's standard.** The Sharpe ratio is above `SPY`'s and the drawdown is smaller, as the claim says. The deflated Sharpe ratio fails, which the thesis named as a refutation. The forecast for the span that holds both was close: a Sharpe ratio of 0.65 to 0.7, a volatility near 13%, and a weight near 50%. But that forecast used numbers known from the earlier trials, so its success says little. The revision did fix what failed before: holding both assets cut the volatility, which switching between them did not. What is left is a diversification gain that a UK taxpayer loses to the rebalance.

## What it did without

- **A gold price before 2004.** The `wanted` entry, the LBMA gold price from 1968, would replace the span with no gold, and add gold's long fall from 1980 to 2001. That is the span most likely to refute the claim.
- **A start condition.** A `when` that needs `GLD` to have 252 bars would start the test in November 2005. It would be a new trial, and this record already shows its numbers above.
- **A rebalance that realises less gain.** A band around the weights, or a rebalance once a year, would defer some of the tax. This trial did not test either. A tax-free account would avoid the tax.

## Literature issues opened

None. #1079 covers Baur and Lucey (2010), and `docs/literature/equal-risk-contribution.md` covers Maillard, Roncalli and Teïletche (2010). No new source was read: this was an unattended run.
