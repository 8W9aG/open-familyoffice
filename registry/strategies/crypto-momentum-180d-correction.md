# Crypto 180-day momentum on BTC and ETH, at half size in a correction

Draw `draw-1208220426`: a revise draw for `crypto-momentum-180d` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## In brief

- **Claim:** Halving a coin's share while its last month is down cuts the drawdown of the 180-day trend rule and raises its Sharpe ratio.
- **Rule:** Each week, hold BTC-USD and ETH-USD in equal shares while their 180-day return is above zero, at half size if the 30-day return is below zero, else bills.
- **Result:** Sharpe +1.17 against buy and hold's +1.05 from 2016 to 2026, with a drawdown of 76% against 88%; rejected.

## What failed in `crypto-momentum-180d`

It holds BTC-USD and ETH-USD each week where the coin's 180-day return is above zero, in equal shares, and bills otherwise. It is a candidate, with a Sharpe ratio of +1.06 against +0.98 for its benchmark, BTC-USD held. But:

- **Its drawdown was 86%**, against the benchmark's 84%. The trend rule gave no protection, which is the main reason to hold one.
- **The fall ran from 2018-01-13 to 2020-04-21**, by the daily returns in its record. It lost 48% in the first quarter of 2018 and 53% in the first quarter of 2020, when BTC-USD lost 10%.
- **A 180-day return is slow to turn.** After a coin has risen several times over, it can fall by half and still be above its price of 180 days before. So the rule holds a full position through the first part of the fall.

## The claim

Halving a coin's share while its 30-day return is below zero cuts the drawdown of the 180-day rule, and raises its Sharpe ratio after costs.

## The mechanism

A slow trend signal has little noise but reacts late to a turn. A fast one reacts early but gives false alarms. When the slow signal is up and the fast one is down, the trend may be turning, so the evidence for a full position is weaker. Goulding, Harvey and Mazzoleni (2023) call this state a Correction. In US stocks, returns after it had more volatility and severe losses. Who loses to it: holders who keep a full position into a turn, because their signal still reads the old rise.

**The evidence against it.** In the same paper, the average return after a Correction was still above zero: it added 1.59 points a year to the stock market's excess return of 5.91. Their case for the blend of the two speeds is less risk, not more return. Also, this family's 7-day rule was rejected, so fast signals on these coins have been costly. The halving can therefore sell into dips that recover, and pay to trade for it.

## The sources

- Goulding, Harvey and Mazzoleni (2023), "Momentum turning points", *Journal of Financial Economics* 149(3), 378–406, doi:10.1016/j.jfineco.2023.05.007. The authors' [open copy](https://people.duke.edu/~charvey/Research/Published_Papers/P158_Momentum_turning_points.pdf) was read in part: the introduction, the definitions of the states, and Table 3. The main results are for the US stock market from January 1969 to December 2018, so the sample ends on 2018-12-31. The paper has no crypto. Crossref shows no retraction.
- Liu and Tsyvinski (2021), for momentum in crypto, as `crypto-momentum-180d` cites it (#1158).
- `crypto-momentum-180d`'s record. The dates of its drawdown were read before this rule was chosen, so the part of the test before 2020 is not independent of the choice.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is `crypto-momentum-180d`'s rule, unchanged.
- **Share:** the coins held split the book equally, as before. So one coin alone has the whole book.
- **Correction:** if the coin's return over the last 30 daily bars is below zero, its share is halved. The rest is in three-month bills.

The paper's signals are 12 months and 1 month, long or short. Its middle speed is the mean of the two positions. For a rule that is only long or flat, that mean is one half in a Correction. 30 bars is one month of a market that trades each day. Neither number was tuned: one value of each is tested, once.

The paper's middle speed also changes its position in a Rebound, when the slow signal is down and the fast one is up. A long or flat blend would hold half there. This rule doesn't, because the fault to fix is a late exit, and one change can be judged by itself.

The benchmark is the same as `crypto-momentum-180d`'s.

## The result expected, and what refutes it

Expected: a drawdown under 75%, a Sharpe ratio after costs above `crypto-momentum-180d`'s on the same data, and a lower return a year. Turnover rises.

Refuted if the Sharpe ratio after costs isn't above `crypto-momentum-180d`'s on the same data, or if the drawdown is 75% or more. The deflated Sharpe ratio now counts 8 trials, and the family's candidates pass it by less than 0.01, so a label of rejected is possible even if the thesis holds.

## The result

The test: `scripts/backtest.py crypto-momentum-180d-correction --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-01-19 to 2026-12-07 (3,976 periods). Idle cash earns the three-month bill rate, and the run pays the harness's costs. The returns are before UK tax. The rule was run once, with the values that the thesis gives.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.977 against the level of 0.95, over the family's 8 trials, and StepM rejects a zero alpha. One gating check fails: the mean excess over the benchmark after costs and tax is −0.0272% a period.

| Metric | This rule | `crypto-momentum-180d` | BTC-USD held |
| --- | --- | --- | --- |
| A year | +62.3% | +63.0% | +55.4% |
| Volatility | 52.2% | 62.8% | 66.7% |
| Sharpe ratio | +1.14 | +1.06 | +0.96 |
| Max drawdown | −75.6% | −86.0% | −83.8% |
| Deflated Sharpe ratio | 0.977 | 0.956 | |
| Mean gross exposure | 59.4% | 72.5% | 100% |
| Turnover a period | 2.21% | 1.65% | |

Both rules' numbers are from runs on the same data. The benchmark is BTC-USD alone, because ETH-USD lists later.

**The thesis is refuted by its own test, by a small margin.** It set two conditions, and one failed:

- **The Sharpe ratio rose,** from +1.06 to +1.14, as expected. The volatility fell by a sixth, and the return a year fell by less than one point. Costs take 17% of the Sharpe ratio before costs, within the limit of a third.
- **The drawdown was 75.6%, not under 75%.** It is 10 points less than `crypto-momentum-180d`'s, but it is still a loss of three quarters of the book. It has the same dates, 2018-01-13 to 2020-04-21.

**Where the gain came from.** The rule lost less in the two quarters that the thesis names: 30% against 48% in the first quarter of 2018, and 32% against 53% in the first quarter of 2020. Those quarters were known when the rule was chosen. From May 2020, after that fall, the Sharpe ratio is +0.98 against +0.93. So the gain has the same sign there, but it is smaller. Whether either difference is more than chance wasn't tested.

**After the source.** The edge over the benchmark didn't hold after the paper's sample. From 2019, the Sharpe ratio is +0.70 against BTC-USD's +0.83, with a mean excess of −0.051% a period. To the end of 2018, it was +2.22 against +1.36. `crypto-momentum-180d` had +0.61 from 2019, so the revision improved the rule, but not enough to beat the coin held.

**What is left to fix.** The rule still puts the whole book in one coin when only that coin's slow trend is up. The thesis left that unchanged. In `crypto-momentum-90d-capped`, a cap of half the book a coin came with a drawdown of 67% against 87%. The cap and the halving weren't tested together.

## Its family's trials

This trial makes 8 in the family of `crypto-momentum`, so the 7 earlier members were rerun, on data to 2026-12-07. No verdict changes. The deflated Sharpe ratios of the three earlier candidates are now close to the level of 0.95: 0.956 for `crypto-momentum-180d` (0.959 before), 0.956 for `bitcoin-momentum-180d-vol-target` (0.959 before) and 0.952 for `crypto-momentum-90d-capped` (0.956 before). One more trial could move the last one below it.

**Note (2026-12-15, draw-1215194630).** `crypto-momentum-90d-band` became the 13th trial in the family. The family's rerun, on data to 2026-12-14, gives this unit a deflated Sharpe ratio of 0.951 over 13 trials, against 0.947 in its last record. That is just above the level of 0.95, so its verdict changes from rejected to candidate. Its rule and its Sharpe ratio, +1.17, don't change. Each member's DSR rose a little in this rerun. The new trial's Sharpe ratio is near the family's mean, so it narrows the spread of Sharpe ratios that the DSR reads, and one more day of bars came in. So the margin is small, and a later trial can move it back.

**Note (2026-12-19, draw-1219060913).** `crypto-xtz-beats-bitcoin-hourly` became the 15th trial in the family. The family's rerun, on data to 2026-12-18, gives this unit a deflated Sharpe ratio of 0.947 over 15 trials, against 0.955 over 14 in its last record. That is below the level of 0.95, so its verdict changes from candidate to rejected. Its rule and its Sharpe ratio, +1.17, don't change. The new trial's Sharpe ratio, +0.47, is far below the family's others, so it widens the spread of Sharpe ratios that the DSR reads.

## What it did without

- **A crypto sample in the source.** The paper's states are for stock markets, where a month is a smaller part of a cycle.
- **Quoted crypto spreads.** The harness estimates these coins' spreads from daily ranges (#1175). This rule trades a third more than `crypto-momentum-180d`, so it depends more on that estimate.
- **A cross-section with dead coins.** Both coins are survivors (#663), and they were chosen with that known.

## Literature issues opened

Issue #2291 asks for a review of Goulding, Harvey and Mazzoleni (2023). #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-09 (draw-1209162107):** `crypto-momentum-cross-section-3w` makes 10 trials in the family. Over 10 trials the deflated Sharpe ratio falls from 0.976 to 0.938, under the level of 0.95, so the verdict changed from candidate to rejected. The new trial's Sharpe ratio, +0.10, is far below the others, so it widens the spread of the family's Sharpe ratios, and the DSR's bar rises with that spread. The rule, the data and the Sharpe ratio, +1.14, are unchanged.
