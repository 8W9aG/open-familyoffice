# REITs with a real-yield exit, and SPY on calendar days, half each

Draw `draw-1228175032`: a revise draw for a daily portfolio in the real estate market. It revises `equities-daily-four-rules-hrp`. This thesis was written before any test of this portfolio.

## What failed in `equities-daily-four-rules-hrp`

That portfolio held two calendar rules on SPY, an earnings rule on the S&P 100 and `vnq-real-yield`, by hierarchical risk parity over 63 days. Its verdict is `rejected`, with a Sharpe ratio of +0.11 and a drawdown of 65%. Three things failed:

- **The weighting took each sleeve's cash away.** A windowed weighting gives a sleeve in bills weight 0. So a rule that held alone held the whole book, and the book was more volatile than each member.
- **Its REIT sleeve lost money.** `vnq-real-yield` left `VNQ` on any rise in the real yield. It chose its days no better than chance, and costs took all of its return.
- **It traded too much.** Each time one sleeve entered or left, the weights of the others changed. In the latest record, costs take 45% of the Sharpe ratio before costs.

The earnings rule has a fault of its own. The write-up of `equities-daily-trend-dip-put-write-equal` left `pead-sp100-sue` out because that rule's own write-up finds no drift in its releases before costs. Its universe is also mostly today's survivors.

## The claim

Put half of the capital in a REIT rule that leaves only after a large rise in the real yield. Split the other half between two calendar rules on `SPY`. Leave the capital of a rule that is out of the market in bills. This book has a higher Sharpe ratio over bills than each of its three rules alone, and it earns more than its exposure to `SPY` and `VNQ` explains.

## The mechanism

- **REITs, outside real-yield shocks.** `vnq-real-yield-shock-band` holds `VNQ`, and moves to bills after the 10-year TIPS yield rises more than 0.5 points in 126 days, until the rise has passed. A shock raises the cost of a REIT's debt and lowers the value of its buildings faster than rents can follow. Holders who keep REITs for the dividend through the shock lose to the rule.
- **Stocks at the turn of the month.** `equity-turn-of-month` holds `SPY` over the last trading day of a month and the first three of the next. Salaries, pensions and fund inflows arrive then, and their buyers pay a higher price.
- **Stocks in the even weeks of the FOMC cycle.** `fomc-cycle-even-weeks` holds `SPY` in weeks 0, 2, 4 and 6 after each scheduled meeting. Holders are paid for the risk of news from the Fed in those weeks.

**Why the mix should help.** The three reasons to leave the market are not related: a six-month change in a yield, the day of the month, and the weeks since a meeting. So the book is seldom fully in the market by accident, and a loss in one rule is not a reason for a loss in another.

**Why these weights.** Hierarchical risk parity first splits the capital between groups of similar assets, and then inside each group. The two `SPY` rules hold the same asset, so they are one group, and `VNQ` is the other. This portfolio keeps that idea and drops the estimate: half for each asset, and a quarter for each `SPY` rule. A fixed weight reads no variance, so a rule in bills keeps its share in bills. DeMiguel, Garlappi and Uppal (2009) find that weights estimated from past returns seldom beat fixed ones out of sample.

**The case against it.** `VNQ` and `SPY` have a correlation of 0.74 in daily returns (`docs/tickers/VNQ.md`). When all three rules hold, the book is a plain mix of stocks and REITs. `VNQ` is also more volatile, so half of the capital there is more than half of the risk. The mix can then do no better than its best rule.

## The sources

- López de Prado (2016), reviewed in [hierarchical risk parity](../../docs/literature/hierarchical-risk-parity.md), for the split by group.
- DeMiguel, Garlappi and Uppal (2009), reviewed in [optimal versus naive diversification](../../docs/literature/optimal-versus-naive-diversification.md), for fixed weights.
- Banati, van Hofwegen, Wander and Tremblay (2015), reviewed in [REIT interest rate risk](../../docs/literature/reit-interest-rate-risk.md), for the effect of yields on REITs.
- The members' sources, as their write-ups give them.

No source tests this mix, and a portfolio spec has no `source` field. So the harness gives no split at a source's date.

**The choice carries hindsight.** I knew the records of all the rules before I chose:

- The REIT family has three members, with Sharpe ratios of −0.20, +0.58 and +0.28. I took the best one, which is not the latest. Its own idea came from a report that had read the history to 2026-12-22.
- I left out the earnings rule after I read what other write-ups say of it.
- `docs/analyses/shared-pool.md` had already run the old four rules at equal weights. The Sharpe ratio was +0.25 there, against +0.09 in the shared pool. So I knew that fixed weights had helped the old book.

So the spec sets `chosen_by_results: 2026-12-29`. The portfolio can't earn "paper trade" until later returns pass on their own. The harness also judges a portfolio as one trial, so its deflated Sharpe ratio doesn't count the first portfolio. I did not compute any mix or correlation of these three sleeves before this thesis.

## What the dependency graph says

The report on `VNQ` says that the latest graph records no usable edge for it. The report on `DFII10` says the same for the yield. `SPY` has no report. No sleeve rests on an edge, so the graph gives this thesis no support.

## The exact rule

- **Sleeves, unchanged:** `vnq-real-yield-shock-band` at 0.5, `equity-turn-of-month` at 0.25 and `fomc-cycle-even-weeks` at 0.25. Each acts each day.
- **Cash:** a rule that is out of the market keeps its share in three-month bills.
- **Buffer:** `buffer: 0.1`. A net weight stays while its target is within 10% of its size. The aim is to stop small daily orders that only undo the drift of prices. An entry or an exit of any rule moves a weight by more than that.
- **Benchmark:** the harness's own, `SPY` and `VNQ` bought and held.

I try no other weight, buffer or sleeve.

## The result expected, and what refutes it

I judge the claim on the days from 2004-10-01, the first day of the REIT rule's own record, because before that the book has only the `SPY` rules. The figures come from the daily returns in the record, over bills.

Expected: a Sharpe ratio of about +0.6, a volatility of about 14% a year, a maximum drawdown of 25% to 35%, and costs below 15% of the Sharpe ratio before costs.

Refuted if one of these is true:

- The Sharpe ratio is at or below that of the best member alone, on the same days.
- The alpha to `SPY` and `VNQ` together has a t-statistic below 2, with Newey–West errors of 21 lags. Then the book is mostly a smaller holding of the two funds.
- Costs take a third or more of the Sharpe ratio before costs. Then the revision didn't fix the trading of the first portfolio.

I also report the figures without 2008 and 2022, the two years that made the REIT rule's record.
