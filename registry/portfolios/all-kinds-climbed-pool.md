# The climbed pool of every kind of strategy

Issues #3481 and #3485. The sections before *The result* were written before the pool was evaluated. The climb's own figures were known then.

## In brief

- **Claim:** Strategies of every kind, sharing one pool of capital and each held only in its market regime, beat the best of them alone.
- **Rule:** Hold ten strategies at the sizes that the climb found, each only while its regime holds, and use at most 87% of the capital.
- **Result:** Sharpe +1.08 from 2000 to 2026, below its best member's, with a drawdown of 13%, and a loss against bills in the five years before those that the climb chose from; rejected.

## The claim

One pool of capital, shared by strategies of every kind, gives a Sharpe ratio over bills above each member's own. The members are seldom in the market at the same time. So capital that one leaves idle works for another.

## How the members were found

- **The candidates.** The climb read the backtest records of 591 strategies, whatever their verdict. They cover shares, bonds, crypto, futures, currencies, sports bets and prediction markets. Controls, such as a placebo, were left out (#3483).
- **The regimes.** Each strategy could join as itself, or held only in one of four market regimes. `registry/regimes.yaml` fixed the regimes before any climb read them (#3484). That makes 2,955 candidates.
- **The score.** At each step, the climb added the candidate that most raised the pool's return at a volatility of 10% a year. A candidate joined only when the 5% bootstrap quantile of its rise was above 0.
- **The caps.** The maintainer asked to see caps on capital use up to 10 times the capital. This pool is the climb at a cap of 1, so it borrows nothing. It also had the highest Sharpe ratio of the five caps. The page shows them all.

## The exact rule

- Each member trades by its own spec, at the size that `pool.sizes` gives.
- A member with a gate asks for capital only while its regime holds. The label reads only values known by the start of the day.
- The members share a budget of 87.4% of the capital. When they ask for more, each is scaled down pro rata. The rest is in bills.

## Hindsight

The pool was chosen from the same years that its backtest covers. So the backtest is in sample for the choice of members, their sizes and their gates. Seven of the ten members are rejected strategies on their own records. The climbs for this pool scored 252,868 pools, with and without regimes and with and without controls. The verdict counts them all. Only periods after 2026-12-18 are out of sample.

## The result expected, and what refutes it

The climb charges nothing for a switch at a gate, and this evaluation does. So the Sharpe ratio should be below the climb's 2.40. The pool should fail the deflated Sharpe ratio check. The best of that many trials with no edge would be expected to reach a Sharpe ratio of about 12.

The claim is refuted if the pool's Sharpe ratio is not above its best member's on the same periods. It is also refuted if paper trading gives a Sharpe ratio of 0 or less over a year.

## The result

The test: `scripts/backtest_portfolios.py --betting all-kinds-climbed-pool`, run once. The record has 60,183 periods, from 2000-01-03 to 2026-12-18. The verdict is **rejected**.

| | The pool, net of costs |
|---|---:|
| Return a year | +10.8% |
| Volatility a year | 7.4% |
| Sharpe ratio over bills | +1.15 |
| Maximum drawdown | 12.8% |
| Mean gross exposure | 10.5% |
| Deflated Sharpe ratio, over 252,868 trials | 0.00 |

**The edge is in the years that chose it.** The climb read only 2016 and later. This table splits the returns over bills by day.

| Period | Sharpe ratio | Excess return a year | What the period is |
|---|---:|---:|---|
| 2010-11-23 to 2015-12-31 | +0.28 | +2.1% | The climb never saw it |
| 2016-01-01 to 2026-12-18 | +1.96 | +19.9% | The climb chose from it |

The standard error of the first Sharpe ratio is about 0.44. So those five years don't show an edge, and they don't rule out a small one. They are not a clean test either. Crypto has history only from late 2015, and the authors of each strategy could see those years. Before 2010-11-23 the pool is almost all in bills. The store has no VIX value that was known before that day, so the `fear` and `calm` gates stay shut.

**The checks.**

- It fails the deflated Sharpe ratio check, as expected.
- It fails three checks on its football bets. The model's forecasts are no better than the closing odds, by the log score and by the Brier score. The bets also got worse prices than the closing odds, by 0.68% on average. The bets did return 6.45% of the stakes.
- It passes the look-ahead, StepM, drawdown, position and excess return checks.

**Against the expectation.** The pool's Sharpe ratio from 2016 is below the climb's 2.40, as expected. The evaluation charges each switch at a gate, and the climb doesn't. No run here measures how much of the gap that explains. The pool's Sharpe ratio is above its best member's, `crypto-dollar-falling`, on the whole span. So the backtest does not refute the claim, but the trials and the earlier years give it little support.

**Two members carry the pool.** `crypto-dollar-falling` is 45% of its risk and the football bets are 36%. Together they give about 69% of its return. The pool lost about 10% against bills in 2026 to date.

**Each member matches its own backtest.** The weekly returns of each member in this run have a correlation of 0.995 or more with those of its own record from 2016. So no member sat in bills for want of data.

## What would change this

Only new data can. The pool is `prelive`. If a person promotes the pool and its members, paper trading gives returns that no climb has seen.

**Note, 2026-12-23 (#3970): the check "excess after costs and tax" is now after tax.** Before, the harness took no tax off a pool of mixed kinds of strategy, although the check's name said so. The gap over bills in the monthly check is now 0.0895, with a one-sided p-value of 0.055, so the check still passes. One sleeve, `cad-decision-days-gap-trend`, held short positions, so it stays before tax. The run is also the first with price impact (#3492) and with the monthly test (#3583). The return a year goes from 10.8% to 10.5%. The verdict is still "rejected". The returns in the record and in the text above stay before tax.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +10.47% | +10.41% |
| Sharpe ratio, net | +1.112 | +1.105 |
| Maximum drawdown | -13.0% | -13.0% |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The verdict does not change.

Three members changed in this rerun. `cad-decision-days-gap-trend` holds the pair. `crypto-dollar-falling` and `crypto-range-breakout` hold none: their returns moved on 477 and 195 of 60,190 bars, by at most 0.25 points, for a reason that this rerun did not trace.

## Rerun on the corrected SEC filings (2026-12-30, #4857)

**The claim is now refuted.** The pool's Sharpe ratio over the bills is below its best member's on the same periods.

`piotroski-f-score-sp100` reads the SEC filings of its companies. #4659 corrected how they are read and reran that strategy, but not this pool. So the pool's sleeve sat in bills on days when the strategy held stocks, such as in March 2020. This run is as of the same time as the earlier record. The sleeve now agrees with the strategy's own record on each of their 4,142 shared days. It differs from the earlier sleeve on 184 days, in 2011, 2012, 2019 and 2020. No other member's returns alone moved by more than 0.02 points on a day.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +10.41% | +8.37% |
| Volatility a year | 7.4% | 10.4% |
| Sharpe ratio, net | +1.105 | +0.633 |
| Maximum drawdown | -13.0% | -47.9% |
| Excess after costs and tax | pass (p = 0.059) | fail (p = 0.322) |
| Deflated Sharpe ratio | 0.000 | 0.000 |

This table splits the returns over bills by day, as *The result* does.

| Period | Sharpe ratio before | Sharpe ratio after | `crypto-dollar-falling` alone |
|---|---:|---:|---:|
| 2000-01-03 to 2026-12-18 | +1.12 | +0.64 | +0.94 |
| 2010-11-23 to 2015-12-31 | +0.20 | -0.15 | not a full history |
| 2016-01-01 to 2026-12-18 | +1.91 | +1.06 | +1.49 |

- **March 2020 makes the drawdown.** The pool fell 47.9% from 2020-02-14 to 2020-03-18, and lost 18.4% on the last day alone. The `fear` gate lets this sleeve ask for capital only while the VIX is far above its usual level, as it was then. The sleeve's size is 1.38 times its own weights. The drawdown is just inside the cap of 50%.
- **The climb chose on the wrong returns.** It read the strategy's record from before the correction, in which the sleeve missed these losses. So the choice of this member, its size and its gate rests partly on an error in the data. This rerun doesn't climb again, and the spec doesn't change.
- **What the earlier sections say is out of date** where they give the pool's returns, its split by period, the shares of its members and the comparison with its best member.

## Rerun with the share counts of companies with several classes (2026-12-31, #2723)

`piotroski-f-score-sp100` had no current share count for companies such as Alphabet, Meta and Charter, because SEC's company-facts file omits a count that has a share class. The counts now come from the filings, and that strategy was rerun. So this pool was rerun too, as of the same time as the earlier record. The claim stays refuted.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +8.37% | +8.42% |
| Sharpe ratio, net | +0.633 | +0.637 |
| Maximum drawdown | -47.9% | -47.9% |
| Excess after costs and tax | fail (p = 0.322) | fail (p = 0.312) |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The sleeve differs from the earlier one on 62 days, from 2022-10-04 to 2023-01-04. No other member's returns alone moved. The code before the fix, on the same store without the new counts, gives the earlier record exactly.

## Rerun with the debt of companies that changed their tag (2027-01-01, #5132)

`piotroski-f-score-sp100` had no score for companies whose long-term debt `sec-xbrl` had lost, such as Verizon and ExxonMobil. The debt now comes from the tags that they use, and that strategy was rerun. So this pool was rerun too, as of the same time as the earlier record. The verdict stays rejected.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +8.43% | +12.51% |
| Sharpe ratio, net | +0.637 | +0.818 |
| Maximum drawdown | -47.9% | -47.9% |
| Excess after costs and tax | fail (p = 0.312) | pass (p = 0.009) |
| Deflated Sharpe ratio | 0.000 | 0.000 |

The Piotroski sleeve alone differs on 1,507 days, and no other member's returns alone moved. The climb chose this member, its size and its gate on earlier data. So the better numbers are no new evidence for the pool.

## Rerun with each company's own equity (2027-01-01, #5138)

`piotroski-f-score-sp100` computed last year's cutoff of book-to-market from balances that were too old, for 31% of the companies and quarters. A wider total had restated the equity of older years. With that fixed, the strategy was rerun, and so was this pool, as of the same time as the earlier record. The verdict stays rejected.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +12.51% | +14.24% |
| Sharpe ratio, net | +0.818 | +1.116 |
| Maximum drawdown | -47.9% | -14.2% |
| Excess after costs and tax | pass (p = 0.009) | pass (p = 0.0004) |
| Deflated Sharpe ratio | 0.000 | 0.000 |

Most of the change is one quarter. From January to March 2020, the sleeve was in stocks that lost 39%, and now it is in bills. So the better numbers are no new evidence for the pool.

## Rerun with last year's values as a reader had them then (2027-01-01, #5155)

`piotroski-f-score-sp100` dropped a period from last year's book-to-market when the company restated it later. With that fixed, its own record changes in one quarter, January to March 2024. This pool was rerun too, as of the same time as the earlier record. It stays rejected, and its return, Sharpe ratio and drawdown are the same to three decimals. The `fear` gate held the sleeve out of the market in that quarter.
