# Crypto 180-day momentum on BTC and ETH, half the book a coin and half size in a correction

Draw `draw-1209110201`: a revise draw for `crypto-momentum-180d-correction` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## In brief

- **Claim:** Capping each coin at half the book, on top of the halving in a correction, cuts the drawdown of the 180-day crypto trend rule and keeps its Sharpe ratio.
- **Rule:** Each week, hold BTC-USD and ETH-USD at up to half the book each while their 180-day return is above zero, at a quarter if the 30-day return is below zero, else bills.
- **Result:** Sharpe +1.16 against buy and hold's +1.05, drawdown 67% against 88%, DSR 0.923 with price impact (#3492); rejected.

## What failed in `crypto-momentum-180d-correction`

- **Its drawdown was 75.6%,** so its thesis, which asked for less than 75%, was refuted. The fall ran from 2018-01-13 to 2020-04-21, as in `crypto-momentum-180d`.
- **The edge didn't hold after the source's sample.** From 2019, its Sharpe ratio was +0.70 against BTC-USD's +0.83.
- **One coin alone can have the whole book.** When only one coin's 180-day trend is up, the rule puts the whole book in it. Its write-up names this as what is left to fix. In `crypto-momentum-90d-capped`, a cap of half the book a coin came with a drawdown of 67% against 87% for `crypto-momentum-90d`. The cap and the halving weren't tested together.

## The claim

Capping each coin at half the book, as well as halving a coin's share while its 30-day return is below zero, cuts the drawdown of `crypto-momentum-180d-correction`, and keeps its Sharpe ratio after costs.

## The mechanism

When only one of the two coins trends up, the other coin's fall is often the start of a fall in both. BTC-USD and ETH-USD move together, and a coin that falls first tells something about the other. The old rule then doubles its stake in the coin left, at the time when the risk is highest. With the cap, the half of the book that the falling coin leaves goes to bills. The cap also cuts the trades: a coin whose trend turns doesn't make the rule buy more of the other coin. Who loses to it: holders who move the money from a falling coin into the coin still rising, and so keep the whole book in a market that is turning.

**The evidence against it.** The cap also cuts the gain when one coin rises alone for a long time, as BTC-USD did in parts of 2019 to 2021 and 2023 to 2024. The mean gross exposure falls. If those times gave much of the return, the Sharpe ratio can fall too. Also, the cap was chosen because it worked in `crypto-momentum-90d-capped`, so this trial is not independent of that result.

## The sources

- Goulding, Harvey and Mazzoleni (2023), "Momentum turning points", *Journal of Financial Economics* 149(3), 378–406, doi:10.1016/j.jfineco.2023.05.007, for the halving in a Correction, as `crypto-momentum-180d-correction` cites it. Its main sample ends on 2018-12-31. It was published in 2023. The paper has no crypto (#2291).
- Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction` and `crypto-momentum-90d-capped`. Their results were read before this rule was chosen, so the whole test is in sample for the choice of the cap.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. So when one coin alone is held, the other half is in bills. This is the change.
- **Correction:** if the coin's return over the last 30 daily bars is below zero, its share is halved, to a quarter of the book. This is unchanged.
- The rest is in three-month bills.

The cap of a half is 1/N of two coins, as in `crypto-momentum-90d-capped`. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as `crypto-momentum-180d-correction`'s.

## The result expected, and what refutes it

Expected: a drawdown under 70%, a Sharpe ratio after costs not below `crypto-momentum-180d-correction`'s on the same data, a lower return a year, and less turnover.

Refuted if the drawdown is 70% or more, or if the Sharpe ratio after costs is below `crypto-momentum-180d-correction`'s on the same data. The deflated Sharpe ratio now counts 9 trials, and the family's candidates pass it by little, so a label of rejected is possible even if the thesis holds.

## The result

The test: `scripts/backtest.py crypto-momentum-180d-correction-capped --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-01-19 to 2026-12-08 (3,977 periods). Idle cash earns the three-month bill rate, and the run pays the harness's costs. The returns are before UK tax. The rule was run once, with the values that the thesis gives.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.979 against the level of 0.95, over the family's 9 trials, and StepM rejects a zero alpha. One gating check fails: the mean excess over the benchmark after costs and tax is −0.0395% a period.

| Metric | This rule | `crypto-momentum-180d-correction` | BTC-USD held |
| --- | --- | --- | --- |
| A year | +58.0% | +62.2% | +55.3% |
| Volatility | 47.2% | 52.1% | 66.7% |
| Sharpe ratio | +1.16 | +1.14 | +0.96 |
| Max drawdown | −65.8% | −75.6% | −83.8% |
| Deflated Sharpe ratio | 0.979 | 0.976 | |
| Mean gross exposure | 49.7% | 59.4% | 100% |
| Turnover a period | 1.60% | 2.21% | |

Both rules' numbers are from runs on the same data. The benchmark is BTC-USD alone, because ETH-USD lists later.

**The thesis held on its own test.** Both of its conditions passed:

- **The drawdown was 65.8%,** under the 70% that the thesis set, and 10 points less than `crypto-momentum-180d-correction`'s. It has the same dates, 2018-01-13 to 2020-04-21.
- **The Sharpe ratio after costs was +1.16,** not below the +1.14 of `crypto-momentum-180d-correction`. The difference is small, and whether it is more than chance wasn't tested. The return a year fell by 4 points, and turnover fell by more than a quarter, as expected. Costs take 14% of the Sharpe ratio before costs.

**Where the gain came from.** Nearly all of it came in one quarter. In the first quarter of 2020, the rule lost 16% against 32%, because one coin alone was held and the cap kept half the book in bills. In the first quarter of 2018 the two rules lost the same 30%: both coins were held, so the cap didn't bind. In the second quarter of 2022 it lost 4% against 14%. So the cap cuts the loss only when the two coins' slow trends disagree. That fall in 2020 was known when the cap was chosen.

**After the source.** The edge over the benchmark didn't hold after the paper's sample. From 2019, the Sharpe ratio is +0.74 against BTC-USD's +0.83, with a mean excess of −0.056% a period. To the end of 2018, it was +2.16 against +1.36. `crypto-momentum-180d-correction` had +0.70 from 2019.

## Its family's trials

This trial makes 9 in the family of `crypto-momentum`, so the 8 earlier members were rerun, on data to 2026-12-08. One verdict changed: `crypto-momentum-90d-capped` fell from candidate to rejected, as its deflated Sharpe ratio went from 0.952 to 0.9496, under the level of 0.95. Its write-up has a dated note. The other candidates stay candidates, close to the level: 0.954 for `crypto-momentum-180d` and for `bitcoin-momentum-180d-vol-target`, and 0.976 for `crypto-momentum-180d-correction`.

## What it did without

- **A crypto sample in the source.** The paper's states are for stock markets.
- **An independent test of the cap.** The cap was chosen after `crypto-momentum-90d-capped`'s result, and the fall that it fixes was known.
- **Quoted crypto spreads.** The harness estimates these coins' spreads from daily ranges (#1175).
- **A cross-section with dead coins.** Both coins are survivors (#663), and they were chosen with that known.

## Literature issues opened

None. Issue #2291 asks for a review of Goulding, Harvey and Mazzoleni (2023), and #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-09 (draw-1209162107):** `crypto-momentum-cross-section-3w` makes 10 trials in the family. Over 10 trials the deflated Sharpe ratio falls from 0.979 to 0.944, under the level of 0.95, so the verdict changed from candidate to rejected. The new trial's Sharpe ratio, +0.10, is far below the others, so it widens the spread of the family's Sharpe ratios, and the DSR's bar rises with that spread. The rule, the data and the Sharpe ratio, +1.16, are unchanged.

**2026-12-15 (draw-1215094754):** `bitcoin-momentum-horizon-blend` makes 12 trials in the family. Its Sharpe ratio of +1.07 narrows the spread of the family's Sharpe ratios slightly, so over 12 trials the deflated Sharpe ratio rises from 0.949 to 0.951, above the level of 0.95, and the verdict changed from rejected to candidate. The rule is unchanged; on data to 2026-12-13 its Sharpe ratio is +1.18 against buy and hold's +1.05.

**Note, 2026-12-23 (#3492): the verdict is now "rejected", not "candidate".** Protocol version 15 charges square-root price impact on each price fill, with `Y = 0.5`. The Sharpe ratio over the bills goes from +1.18 to +1.16, and the deflated Sharpe ratio goes from 0.951 to 0.912, under the level of 0.95. The text above gives the record before price impact.
