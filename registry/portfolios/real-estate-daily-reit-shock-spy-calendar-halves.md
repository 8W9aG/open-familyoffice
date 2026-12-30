# REITs with a real-yield exit, and SPY on calendar days, half each

Draw `draw-1228175032`: a revise draw for a daily portfolio in the real estate market. It revises `equities-daily-four-rules-hrp`. This thesis was written before any test of this portfolio.

## In brief

- **Claim:** A REIT rule and two stock calendar rules, each at a fixed share, beat each rule alone and earn an alpha to both funds.
- **Rule:** Hold VNQ with half of the capital except after a real-yield shock, and SPY with a quarter for each of two calendar rules; the rest stays in bills.
- **Result:** Sharpe +0.59 against buy and hold's +0.46 from 1993 to 2026, with a drawdown of 26% against 63%; candidate.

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

## The result

The harness says **candidate**. The run covers 1993-02-01 to 2026-12-24, 8,534 daily periods, on Yahoo Finance's daily bars of `SPY` and `VNQ`, FRED's `DFII10` and bill rate, and the FOMC calendar. It was the only run, and nothing changed after it. All returns here are net of costs and before UK tax, with dividends net of the tax withheld at source.

The deflated Sharpe ratio is 1.000 over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The pool check passes: against random timing at the same exposure, the p-value is 0.009. None of these three figures counts the hindsight in the choice of the sleeves. Two checks that decide the verdict fail:

- **Excess after costs and tax.** The monthly Sharpe ratio over bills is below the benchmark's by 0.113.
- **Member selection.** No period ends after the day when I chose the sleeves by their results.

One warning also fails: the lower tail exponent is 1.92 ± 0.09, so large losses are more frequent than the error estimates assume.

The claim is judged from 2004-10-01, over 5,594 days. I computed this table from the daily returns in the records. The Sharpe ratios are over bills, which earned 1.9% a year. The alpha is to `SPY` and `VNQ` together, both bought and held.

| From 2004-10-01 | A year | Volatility | Sharpe | Max drawdown | Alpha a year (t) |
| --- | ---: | ---: | ---: | ---: | ---: |
| **This portfolio** | +9.1% | 13.7% | +0.57 | 26.3% | +3.3% (2.03) |
| `fomc-cycle-even-weeks` alone | +8.4% | 13.9% | +0.52 | 27.0% | +1.8% (0.93) |
| `vnq-real-yield-shock-band` alone | +11.1% | 22.3% | +0.50 | 42.5% | +5.6% (2.08) |
| `equity-turn-of-month` alone | +3.9% | 7.6% | +0.30 | 14.8% | +0.6% (0.44) |
| `SPY` | +10.6% | 18.9% | +0.53 | 55.4% | |
| `VNQ` | +6.9% | 28.1% | +0.31 | 73.5% | |

## Did the thesis hold?

**On its own tests, yes, but by small margins. It rests on 2008 and 2022.** None of the three refutations came true:

| Test | Limit | Result | Refuted |
| --- | --- | --- | --- |
| Sharpe ratio | above the best member's +0.52 | +0.57 | no |
| t-statistic of the alpha to `SPY` and `VNQ` | at least 2 | 2.03 | no |
| Share of the Sharpe ratio before costs that costs take | below a third | 11% | no |

The figures were also close to those expected: a Sharpe ratio of about +0.6, a volatility of about 14% and a drawdown of 25% to 35%.

**The gap to the best member can be chance.** A block bootstrap of the daily returns (21-day blocks, 2,000 draws) gives a 90% interval of −0.19 to +0.29 for the gap of 0.05. The gap is at or below 0 in 35% of the draws.

**The alpha comes from the two years that I knew about.** The next table leaves out whole calendar years:

| Years | Portfolio | Best member | `SPY` | Alpha a year (t) |
| --- | ---: | ---: | ---: | ---: |
| All | +0.57 | +0.52 | +0.53 | +3.3% (2.03) |
| Without 2008 and 2022 | +0.63 | +0.60 | +0.84 | +0.7% (0.67) |
| Without 2008, 2009 and 2022 | +0.62 | +0.57 | +0.83 | +0.2% (0.20) |

In 2008 the portfolio made 4.4%, while `SPY` and `VNQ` bought and held lost 37.3%. In 2022 it lost 1.8%, and they lost 22.0%. The REIT rule was chosen because it had left the market in those two years. In all other years together, `SPY` alone did better for its risk, and the alpha is close to zero.

**It has been weaker lately.** To 2014 the Sharpe ratio was +0.72, against +0.39 for the benchmark. From 2015 it was +0.40, against +0.49.

## What the revision fixed

Over the 5,587 days that both records share from 2004-10-01, the first portfolio had a Sharpe ratio over bills of +0.06, a volatility of 20.4% and a drawdown of 65.4%. This one had +0.57, 13.7% and 26.3%.

- **The clock is gone.** The volatility is below that of the largest sleeve, because a rule that holds alone keeps only its own share.
- **The costs fell** from 45% of the Sharpe ratio before costs to 11%.
- **The sleeves do add up.** Their daily returns over bills have correlations of 0.22 to 0.47.

The weights, the REIT rule, the earnings rule and the buffer all changed in one step. So this test can't say how much each change gave.

The turn-of-month rule adds nothing here. With no costs of the mix itself, half in the REIT rule and half in the FOMC rule has a Sharpe ratio of +0.59, against +0.58 for the three sleeves without the buffer. I found that after the test, so it is not a reason to drop the rule in a new trial on the same data.

## What it did without

- **Returns after the choice.** Only later returns can show that the REIT rule works outside 2008 and 2022. It needs a new real-yield shock.
- **More property crashes.** `DFII10` starts in 2003 and `VNQ` in 2004, so the sample has one property crash and one large rise in yields.
- **A trial count for a portfolio's family.** The harness judges this as one trial, though it is the second portfolio of its line. A portfolio spec has no `family` field.

## Literature issues opened

None. The sources above have reviews. The `SPY` rules' sources are in open issues: Cieslak, Morse and Vissing-Jorgensen (2019) in #1298, Lakonishok and Smidt (1988) in #1313, and McConnell and Xu (2008) in #1314.

## Rerun with a registered spread (2026-12-30, #4951)

This portfolio holds a strategy that trades `VNQ`, which had no registered spread. Each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2004-09-23, its inception, `VNQ` now pays Vanguard's quoted 1 bp spread. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | candidate | candidate |
| Return a year, net | +8.00% | +8.14% |
| Sharpe ratio, net | +0.575 | +0.588 |
| Maximum drawdown | -26.3% | -25.5% |
| Costs, of capital | 91.3% | 65.0% |

The verdict does not change.
