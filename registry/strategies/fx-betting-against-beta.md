# Betting against beta in G10 currencies, quarterly

## In brief

- **Claim:** Low-beta G10 currencies earn more for their risk than high-beta ones.
- **Rule:** Each quarter, hold the three lowest-beta currencies long and the three highest short, by beta rank, with each side at the same beta.
- **Result:** +1.2% a year against bills' +1.5% a year from 2007 to 2026, with a Sharpe of -0.12 and a drawdown of 10.9%; rejected.

## The claim

Among seven currencies priced in US dollars, those with a low beta to the group's average move earn more for their risk than those with a high beta. A book that is long the low betas and short the high betas, with each side sized to the same beta, earns more than cash.

## The mechanism

Frazzini and Pedersen (2010, [review](../../docs/literature/betting-against-beta.md)) start from investors who can't borrow, or who face margin limits. An investor of that kind who wants more risk buys assets with a high beta. That demand raises the price of high-beta assets, and lowers their later return for each unit of risk. An investor who can borrow takes the other side.

For currencies, the shared risk is the dollar: all seven tend to rise together when the dollar falls. A manager who expects a weaker dollar, and who has a limit on position size, buys the currency that moves most with it. That manager loses to this book. The book's own risk is a funding squeeze, when betas move toward 1 and the hedge fails.

The mechanism is weaker here than in stocks. Currency forwards need little margin, so few currency traders are short of leverage.

## The sources

- **The main source.** Frazzini and Pedersen, "Betting against beta", NBER working paper 16601, December 2010. Its sample ends in 2009. The spec sets `sample_end: 2009` and `published: 2010`. Its currency factor has a Sharpe ratio of 0.31 before costs (Table IX), far below its 0.75 for US stocks.
- **What argues against it.** Novy-Marx and Velikov ([review](../../docs/literature/betting-against-betting-against-beta.md)) trace much of the stock result to small stocks and to the way it is built.
- **A related unit, known before this test.** `fx-illiquid-minus-liquid` holds the two most volatile of these seven currencies long and the two calmest short, each week. It earned slightly more than cash and was rejected. Volatility and beta are related, so that result counts against this thesis.

## What the dependency graph says

The reports on `CADUSD`, `USDCAD`, `USDCHF` and `EURUSD` say that the latest build has no usable edge into those pairs. The draw suggested five edges into `CHFUSD` and `JPYUSD` from the build as of 2020-01-01. Each says that one series leads one pair. This rule ranks pairs on how they move together, so it uses none of them. They neither support nor oppose it.

## The rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. A long position is long the foreign currency.
- **The market:** the equal-weighted average of the seven currencies' daily returns. The spec builds it as the product of the seven prices, whose daily return is about seven times that average.
- **Beta:** each currency's beta to that market over the last `window: 252` daily bars, the paper's one year. The grammar has no covariance, so the rule uses an identity. With `x` a currency's return and `P` the product's return, the variance of `x + P` less the variance of `x − P` is four times their covariance. So beta is 7/4 of that difference, over the variance of `P`. The seven betas average 1.
- **Weights:** at the start of each quarter, each currency is weighted by its beta rank's distance from the mean rank, as in the paper. The three lowest betas are long and the three highest short, with half of the book on each side. The middle rank gets nothing.
- **Beta hedge:** each position is then multiplied by 1 / (1 + beta). That is half of the inverse of the paper's shrunk beta, 0.5 + 0.5 × beta. So the two sides have the same shrunk beta, at about half the size of the paper's unit-beta sides.
- **Carry, costs and benchmark:** each pair earns or pays its three-month rate gap, and pays its spread and commission. The benchmark is cash.

This is one trial. The window, the shrinkage and the rank weights are the paper's. The quarterly step is the draw's: the paper rebalances each month. The paper adds five lagged days to its beta for assets that trade at different times. The seven pairs close at the same time, so this rule leaves the lags out.

## The result expected, and what refutes it

I expect a Sharpe ratio from −0.1 to 0.3 after costs, and a low volatility, because the beta hedge takes out most of the dollar's moves. The thesis is refuted if the mean return isn't above cash's over the full sample, or if it isn't above cash's after 2009.

## The test

`uv run python scripts/backtest.py fx-betting-against-beta` ran one trial on daily bars from 2007-07-03 to 2026-12-22 (5,071 periods). The run starts in 2007 because Yahoo's `AUDUSD` starts on 2006-05-16, and the beta needs a year of bars.

| Measure | The book | Cash |
| --- | --- | --- |
| Return a year | +1.2% | +1.5% |
| Volatility a year | 2.7% | 0.1% |
| Sharpe ratio | −0.13 | — |
| Maximum drawdown | 10.9% | 0.0% |
| Deflated Sharpe ratio, 1 trial | 0.29 | — |

The verdict is **rejected**. The deflated Sharpe ratio is 0.29, under the level of 0.95, and StepM does not reject a zero alpha. Costs aren't the reason: they took 5% of the Sharpe ratio before costs. The mean gross exposure was 52%, because the beta hedge cuts each position.

**After the source.** The harness splits the run at the end of 2009. Before the split, the mean excess over cash was +0.006% a day, over only 647 days. After it, the mean excess was −0.002% a day, over 4,424 days.

**Did the thesis hold?** No. Both conditions that I set for a refutation came true: the mean is below cash's over the full sample, and below it after 2009.

## What the book held

I rebuilt the betas from the same prices at each of the 78 quarter starts. This is a description made after the test, not a new test.

- **The same currencies stayed on each side.** The New Zealand dollar was short in every quarter, and the Australian dollar in 91% of them. Their mean betas were 1.36 and 1.32. The Canadian dollar was long in 82% of quarters and the yen in 73%, with mean betas of 0.79 and 0.61.
- **So it is close to a carry trade in reverse.** It is mostly long the yen and short the two high-rate currencies. Its beta to US stocks is −0.06.
- **It paid in the crisis and lost later.** The daily excess returns over cash sum to +5.6% in 2008. They sum to −3.7% in 2009, −2.9% in 2012, −2.4% in 2013 and −2.7% in 2022. This fits a hedge better than it fits a premium for low beta.

## Checks on the beta

- **The identity is approximate.** Daily returns compound, so the product's return isn't exactly the sum of the seven. On the same bars, the rule's betas differ from regression betas by at most 0.24, in the year after the Swiss franc's jump of 2015-01-15.
- **The bars don't always line up.** The thesis says that the seven pairs close at the same time. But some pairs lack a bar that others have, and the rule then reads the last close.
- **Bad yen bars.** Yahoo's `JPYUSD` falls 15.0% on 2008-12-08 and rises 18.4% the next day, while the pairs with a bar that day rise by 1% to 2%. The bars raise the yen's beta in the year that follows.
- **The effect on the ranks is small.** Against regression betas on the days that all seven pairs share, the ranks differ in 6 of the 78 quarters. Only neighbouring ranks swap. The yen stays the lowest in all six.

## What it had to do without

- **More currencies.** Seven currencies give three on each side, and the same ones stay there. That is close to one fixed bet.
- **A measure of the constraint.** The mechanism rests on investors who can't borrow. Nothing here measures how tight that limit is in currencies.

The spec records under `wanted` the daily rates of the three Scandinavian currencies.

## Literature

Both sources have pages in `docs/literature/`, so I opened no literature issue.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +1.22% | +1.21% |
| Sharpe ratio, net | -0.127 | -0.128 |
| Maximum drawdown | -10.9% | -10.9% |
| Costs, of capital | 1.4% | 1.5% |
| Deflated Sharpe ratio | 0.288 | 0.286 |

The verdict does not change.
