# Nasdaq-100 futures against S&P 500 futures, by last year's winner

## In brief

- **Claim:** Of the Nasdaq-100 and S&P 500 futures, last year's winner earns more than the other in the next week.
- **Rule:** Each week, hold the one with the higher 12-month return, less the last month, long and the other short.
- **Result:** Return −0.8% a year against bills' +1.8% from 2001 to 2026, Sharpe −0.47, with a drawdown of 29%; rejected.

## The claim

Of the Nasdaq-100 and S&P 500 futures, the one with the higher return over the past 12 months, with the most recent month left out, earns more than the other in the next week. So a book that is long the winner and short the loser, at equal value, earns more than bills after costs.

## The mechanism

The two indexes share most of their large companies, so a long and a short position cancel most of the market. What is left is mainly technology and growth companies against banks, energy and other sectors. News on that split arrives slowly: earnings, spending on new technology and the discount rate move over quarters. Investors who react slowly to it, and funds that move money between growth and value after the returns, push the ratio of the two indexes the same way for months. Who loses: investors who rebalance from the winner to the loser too early, and those who hold the lagging index and update late.

The trade can also fail for a known reason. Momentum loses when a long trend turns sharply, as at the end of the dot-com bubble. The `NQ` contract also has a beta above 1 to the market, so the book is long the market while `NQ` leads, and short it while `ES` leads.

## The sources

- **Main source:** Asness, Moskowitz and Pedersen (2013), "Value and Momentum Everywhere" (`docs/literature/value-momentum-everywhere.md`). Its data end in July 2011, and it was published in June 2013. It ranks 18 developed countries' index futures on the past 12 months' return with the most recent month skipped, and reports a gross Sharpe ratio of 0.63 for that factor. This unit moves the rule to two indexes of one country, which the paper did not test.
- **Also:** Moskowitz, Ooi and Pedersen (2012), "Time Series Momentum" (`docs/literature/time-series-momentum.md`), whose persistence lasts from 1 to 12 months.
- **Related units:** the `time-series-momentum-futures-*` units hold each future on its own trend, and the `futures-risk-parity-*` units hold both long. `nasdaq-futures-after-oil-falls` and `nasdaq-futures-leveraged-funds-short` trade `NQ` alone. No unit trades `NQ` against `ES`.
- `docs/tickers/NQ.md` (`data_through: 2026-12-10`) was read before this thesis. Its section 4 gives the yearly returns of `NQ` and `SPY`, which show that `NQ` led in most years after 2008. So this thesis carries some hindsight. The rule and its window come from the paper, not from the report.
- This unattended run read no outside page.

## What the dependency graph says

The thesis rests on no graph edge. The report on `NQ` says that the latest build has no usable edge for it, and `ES` has no report. The draw's suggested edges go into `6E`, `MGC` and `HE`, so they do not bear on this rule.

## The exact rule

- Tickers: `NQ` and `ES`, Yahoo's continuous front months, back-adjusted by ratio at each roll.
- Each week, score each future by its return over 231 weekday bars, read 21 bars back: `lag(return(price(weekdays), formation), skip)`. That is the past 252 bars less the last 21.
- Hold the future with the higher score long and the other short, each at half of the book.
- Parameters: `formation: 231`, `skip: 21`, `one: 1`. They are the paper's 12 months less one, in trading days. No value was searched.
- Benchmark: cash (the three-month bill rate), because the book is long-short.

## The result expected, and what refutes it

Expected: a net Sharpe ratio over bills between 0 and 0.3, with few trades, because a 12-month rank of two indexes changes rarely. One pair has no breadth, so the paper's 0.63 from 18 indexes is out of reach, and the deflated Sharpe ratio is likely to fail.

Refuted if the net Sharpe ratio is not above zero, or if the rule fails the deflated Sharpe ratio. The span after July 2011 is out of the source's sample. If the mean excess over bills is not above zero there, the edge did not last.

## The result

`uv run python scripts/backtest.py nasdaq-sp500-futures-momentum-weekly` ran on 2026-12-23, from 2001-09-25 to 2026-12-21 (6,376 days, `backtests/nasdaq-sp500-futures-momentum-weekly.json`). The verdict is **rejected**.

- **Net:** −0.8% a year at a volatility of 5.2%, against +1.8% for bills. The Sharpe ratio is −0.47, and the largest loss 29.5%.
- **Before costs:** the costs took 129% of the Sharpe ratio before costs (the trading-speed check). So the return before costs was about +2.3% a year and the costs about 2.9% a year. Over bills, that leaves about +0.4% a year before costs, a Sharpe ratio near +0.1. These figures are worked out from the record, so they are close, not exact.
- **Turnover:** 2.4% of the book a day, about six times the book in a year. The check by hand below finds 76 changes of rank in about 25 years, or three a year, and each one reverses both legs.
- **Checks failed:** the deflated Sharpe ratio (0.009 against 0.95, over 1 trial), StepM on alpha, and the excess after costs and tax. The look-ahead oracle, the drawdown cap and the position check passed.
- **Factors:** the book loads on stock momentum (0.12 ± 0.01), so it holds what the thesis meant it to hold. Its alpha against the five factors and momentum is −2.9% ± 0.9% a year.
- **After the source:** the mean excess over bills was −0.013% a day up to July 2011, and −0.008% a day after it. So there was no edge on either side of the date.
- **By year:** the summed daily excess was above zero in 8 of 26 calendar years. The best was 2020 (+9.4%). The worst were 2004 (−10.2%) and 2016 (−10.0%).

So the thesis did not hold. A check by hand on the stored closes, with no roll adjustment and before costs, shows where the return came from. It is not a trial, because it chose nothing:

- `NQ` was the winner in 73% of 1,275 weeks. In those weeks the book made +2.3% ± 1.0% a year.
- `ES` was the winner in the other 27%. In those weeks the book lost 2.5% ± 2.5% a year.

So the small gain came from being long the Nasdaq-100 while it led, and the rule did not find the times when the S&P 500 would lead. A split made after the test is not evidence of an edge.

The costs are likely overstated, as the next section says. With no costs at all the ratio is still near +0.1, which one pair over 25 years cannot tell from zero.

## What it did without

- **Measured spreads.** The registry gives `NQ` and `ES` no quoted spread, so the harness estimates one from Yahoo's daily ranges. `docs/tickers/NQ.md` says that this likely overstates the costs of every strategy that holds them. `databento-cme` is under `wanted` in the YAML.
- **Breadth.** The source ranks 18 countries' futures. The registry has two equity index futures, both of the US.
- **A neutral beta.** The grammar holds each side at half of the book, so the two legs have equal value, not equal beta. The loading on the market is small (0.02 ± 0.01), so this did not decide the result.

## Literature issues

None opened. Both sources that the thesis cites have pages in `docs/literature/`. This unattended run read no outside source.
