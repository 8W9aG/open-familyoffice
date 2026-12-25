# Crypto 180-day momentum on BTC and ETH, capped, halved in a correction, and halved in a volatility spike

Draw `draw-1215212437`: a revise draw for `crypto-momentum-180d-correction-capped-vol-target` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## In brief

- **Claim:** Halving a coin only when its 90-day volatility is above its 365-day volatility keeps a fixed target's drawdown cut and gives back less of the rallies.
- **Rule:** Each week, hold BTC-USD and ETH-USD at up to half the book each while their 180-day return is above zero, halved in a 30-day fall and halved in a volatility spike, else bills.
- **Result:** Sharpe +0.82 against buy and hold's +1.01 from 2016 to 2026, with a drawdown of 60% against 88%; rejected.

## What failed in `crypto-momentum-180d-correction-capped-vol-target`

- **The fixed target bound almost all the time.** A 40% annual volatility is under the usual volatility of BTC-USD and ETH-USD. The book's mean gross exposure fell from the parent's 49.7% to 34.1%.
- **So the scale cut the rallies.** In the fourth quarter of 2020 it made 73% against the parent's 125%, and in the first quarter of 2021 54% against 121%. Its Sharpe ratio after costs, +1.05, was below the parent's +1.16.
- **It did cut the drawdown.** The drawdown fell from 65.8% to 41.5%. In the first quarter of 2018, at a peak of volatility, it lost 7% against the parent's 30%.

So the scale helped at a spike of volatility, and hurt when volatility was high but normal for crypto.

## The claim

Halving a coin's share only when its volatility over the last 90 daily bars is above its volatility over the last 365 daily bars keeps most of the drawdown cut of the 40% target, and gives back less of the rallies. So its Sharpe ratio after costs is above both that of `crypto-momentum-180d-correction-capped` and that of `crypto-momentum-180d-correction-capped-vol-target`.

## The mechanism

Volatility clusters, so a spike of volatility over its own recent level predicts more volatility in the next weeks, and it barely predicts the return (Moreira and Muir 2017). A fixed target can't tell a spike from crypto's normal level. A target relative to the coin's own past year acts only at a spike. This is close to Moreira and Muir's own scale, whose constant gives the managed portfolio the unconditional volatility of the unmanaged one: there, too, the position is cut only when volatility is above its normal level. Here the normal level is the past year, which an investor knew at the time.

Who loses to it: holders who keep a fixed share through a spike of volatility, such as January 2018 or May 2021.

**The evidence against it.**

- **No leverage effect in these two coins.** Baur and Dimpfl (2018) find no asymmetry that can be measured in Bitcoin's or Ether's volatility, and the repo's own estimate agrees (`docs/literature/asymmetric-volatility-cryptocurrencies.md`). So a spike after a rally cuts the share as much as a spike after a fall. The rule adds risk control, not momentum.
- **Spikes in rallies.** Crypto's volatility can rise above its year's level in a rally, as in late 2020 or early 2021, and the halving then cuts the gain. The 365-bar window held March 2020 until March 2021, which may keep the share whole then, but this is not known before the test.
- **Cederburg et al. (2020)** find that volatility-managed portfolios often fail out of sample (`docs/literature/volatility-managed-portfolios-reply.md`).
- **Not independent.** The rule was chosen after the result of `crypto-momentum-180d-correction-capped-vol-target` was read. So the whole test is in sample for the choice of a relative trigger.

## The sources

- Moreira and Muir (2017), "Volatility-Managed Portfolios", *Journal of Finance* 72(4), reviewed in `docs/literature/volatility-managed-portfolios.md`. Its sample ends in 2015. It was published in 2017. It has no crypto.
- Harvey et al. (2018), for the volatility scale of the revised unit (`docs/literature/impact-of-volatility-targeting.md`).
- Baur and Dimpfl (2018), for the absence of a leverage effect in Bitcoin and Ether (`docs/literature/asymmetric-volatility-cryptocurrencies.md`).
- Goulding, Harvey and Mazzoleni (2023), for the halving in a correction (#2291), and Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction-capped` and `crypto-momentum-180d-correction-capped-vol-target`, read before this rule was chosen.

## What the dependency graph says

No research report exists yet for BTC-USD or ETH-USD in `docs/tickers/`. The rule uses no edge of the dependency graph.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. This is unchanged.
- **Correction:** if the coin's return over the last 30 daily bars is below zero, its share is halved. This is unchanged.
- **Volatility spike:** if the standard deviation of the coin's daily changes over the last 90 bars is above that over the last 365 bars, its share is halved. This replaces the 40% target of the book. A coin in both a correction and a spike holds a quarter of its share.
- The rest is in three-month bills.

In the spec, the scale is (1 − ½·[30-day return < 0]) / (2 − [90-bar volatility ≤ 365-bar volatility]). The window of 90 bars is that of the revised unit. The window of 365 bars is one year of the daily bars, which run seven days a week. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as the parent's.

## The result expected, and what refutes it

Expected: a drawdown under 55%, and a Sharpe ratio after costs above the +1.16 of `crypto-momentum-180d-correction-capped` and the +1.05 of `crypto-momentum-180d-correction-capped-vol-target`, on the same data.

Refuted if the drawdown is 55% or more, or if the Sharpe ratio after costs is not above both. The deflated Sharpe ratio counts 12 trials, and every member of the family is rejected, so a label of rejected is likely even if the thesis holds.

## The result

The test: `scripts/backtest.py crypto-momentum-180d-correction-capped-vol-spike --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-07-26 to 2026-12-14 (3,794 periods). The 365-bar window starts the record six months after the parent's. Idle cash earns the three-month bill rate, and the run pays the harness's costs. The returns are before UK tax. The rule was run once, with the values that the thesis gives.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.706 against the level of 0.95, over 14 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.126% a period.

| Metric | This rule | `crypto-momentum-180d-correction-capped` | `…-vol-target` | Buy and hold |
| --- | --- | --- | --- | --- |
| A year | +27.8% | +58.3% | +31.9% | +57.0% |
| Sharpe ratio | +0.87 | +1.20 | +1.11 | +0.98 |
| Max drawdown | −60.3% | −65.8% | −41.5% | −88.2% |

The table compares the three rules on the same days, from 2016-07-26, from each record's daily series of returns after costs. On those series this rule's Sharpe ratio is +0.87. The record's own figures, over the bills, are a Sharpe ratio of +0.82 against buy and hold's +1.01, a volatility of 35.4%, and a mean gross exposure of 38.8%.

**The thesis was refuted.** Both of its conditions failed:

- **The drawdown was 60.3%,** above the 55% that the thesis set. It has the parent's dates, 2018-01-13 to 2020-04-21. In the first quarter of 2018 the rule lost 20%, against the parent's 30% and the fixed target's 7%. A volatility spike over the coin's own year came too late in that fall: the 365-bar window held the rise of 2017, whose volatility was already high.
- **The Sharpe ratio was +0.87 on the same days,** below both the parent's +1.20 and the fixed target's +1.11.

**Where the Sharpe ratio went.** The relative trigger did keep the rally of late 2020: the rule made 125% in its fourth quarter, the same as the parent. But in the first quarter of 2021 it made 78% against the parent's 121%, and in the fourth quarter of 2017 98% against 165%. Volatility rose above its year's level in these rallies, as the evidence against the thesis warned: Bitcoin and Ether have no leverage effect, so a spike follows gains as often as losses. The halving thus cut the rallies, and in the falls it acted later than a fixed target. It cut the return a year by 30 points and the drawdown by only 5.

**After the source.** The harness splits at the end of Moreira and Muir's sample, 2015-12-31, before the record starts, so the whole record is after the source. Its Sharpe ratio there is +0.89 against the benchmark's +1.04. From 2019, on the daily series, the rule's Sharpe ratio is +0.69 against the parent's +0.74, the fixed target's +0.66 and buy and hold's +0.81.

## Its family's trials

This trial makes 14 in the family of `crypto-momentum`, so the earlier members were rerun, on data to 2026-12-14. No verdict changed. `crypto-momentum-180d-correction` and `crypto-momentum-180d-correction-capped` stay candidates, with deflated Sharpe ratios of 0.955 and 0.959. The other members stay rejected.

## What it did without

- **A crypto sample in the source.** Moreira and Muir test equity factors and currency carry, not crypto.
- **An independent test of the trigger.** The relative trigger was chosen after the fixed target's result was read.
- **A scale in proportion to volatility.** The interpreter has no product of two nodes, so the trigger halves the share, where Moreira and Muir scale it by the inverse of the variance.
- **Quoted crypto spreads.** The harness estimates these coins' spreads from daily ranges (#1175).
- **A cross-section with dead coins.** Both coins are survivors (#663), and they were chosen with that known.

## Literature issues opened

None. `docs/literature/` reviews Moreira and Muir (2017), Cederburg et al. (2020), Harvey et al. (2018) and Baur and Dimpfl (2018). #2291 asks for a review of Goulding, Harvey and Mazzoleni (2023), and #1158 holds the review of Liu and Tsyvinski (2021).
