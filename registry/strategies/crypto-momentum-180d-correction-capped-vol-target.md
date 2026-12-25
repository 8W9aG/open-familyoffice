# Crypto 180-day momentum on BTC and ETH, capped, halved in a correction, and scaled to a 40% volatility

Draw `draw-1211084854`: a revise draw for `crypto-momentum-180d-correction-capped` (weekly, crypto). It is a new trial in the family of `crypto-momentum`, whose members stay published. This thesis was written before any test of the rule.

## In brief

- **Claim:** Scaling the capped 180-day crypto trend rule down to a 40% volatility cuts its drawdown and lifts its Sharpe ratio.
- **Rule:** Each week, hold BTC-USD and ETH-USD at up to half the book each while their 180-day return is above zero, scaled down to a 40% volatility, halved in a 30-day fall, else bills.
- **Result:** Sharpe +1.07 against buy and hold's +1.05 from 2016 to 2026, with a drawdown of 42% against 88%; rejected.

## What failed in `crypto-momentum-180d-correction-capped`

- **Its drawdown was 65.8%.** The fall ran from 2018-01-13 to 2020-04-21. In the first quarter of 2018 the cap didn't bind, because both coins were held, and the rule lost 30%.
- **The edge didn't hold after the source's sample.** From 2019, its Sharpe ratio was +0.74 against BTC-USD's +0.83.
- **The family's deflated Sharpe ratio rejected it.** Over 10 trials its deflated Sharpe ratio fell to 0.944, under the level of 0.95.

## The claim

Scaling the book of `crypto-momentum-180d-correction-capped` down to a 40% annual volatility on the last 90 daily bars cuts its drawdown, and lifts its Sharpe ratio after costs, most of all from 2019.

## The mechanism

The cap and the halving cut the share only when one coin's trend turns. At a peak such as January 2018, both coins' 180-day trends are still up and the 30-day returns are often still up, so the rule holds the whole book in two coins whose volatility is at its highest. Crypto volatility clusters, so a book scaled by its trailing volatility holds less at a peak of volatility. Harvey et al. trace the gain to the leverage effect: volatility rises after losses, so the scaled book falls, which works like momentum. Harvey et al. (2018) find that volatility scaling lifts the Sharpe ratio of risk assets, and in this family `bitcoin-momentum-180d-vol-target` cut the drawdown of `bitcoin-momentum-180d` from 72% to 58% and lifted its Sharpe ratio from +0.98 to +1.05. Who loses to it: holders who keep a fixed share through a peak of volatility.

**The evidence against it.** Crypto volatility rises in rallies too, so the scale cuts the position in some up-moves, and the return a year falls. The parent's mean gross exposure was already 49.7%, and its book volatility 47.2%, so a 40% target binds less than it did on Bitcoin alone. The target and the window are taken from `bitcoin-momentum-180d-vol-target`, whose result was read before this rule was chosen. So this trial is not independent of that one.

## The sources

- Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1), for the volatility scale, as `bitcoin-momentum-180d-vol-target` cites it. `docs/literature/impact-of-volatility-targeting.md` reviews it. Its samples end in 2017. It was published in 2018. The paper has no crypto.
- Goulding, Harvey and Mazzoleni (2023), for the halving in a correction (#2291).
- Liu and Tsyvinski (2021), for momentum in crypto (#1158).
- The records of `crypto-momentum-180d-correction-capped` and `bitcoin-momentum-180d-vol-target`. Their results were read before this rule was chosen, so the whole test is in sample for the choice of the scale.

## What the dependency graph says

No research report exists yet for BTC-USD or ETH-USD in `docs/tickers/`. The rule uses no edge of the dependency graph.

## The exact rule

At the start of each ISO week, for each of BTC-USD and ETH-USD:

- **Slow signal:** the return over the last 180 daily bars is above zero. If not, the coin isn't held. This is unchanged.
- **Share:** each coin held has half the book, at most. This is unchanged.
- **Volatility scale:** the capped book is scaled down so that its annual volatility over the last 90 daily bars is 40%. It is never scaled up. This is the change.
- **Correction:** then, if the coin's return over the last 30 daily bars is below zero, its share is halved. This is unchanged. The halving comes after the scale, so a coin in a correction holds less than the 40% target allows.
- The rest is in three-month bills.

The target of 40% and the window of 90 bars are those of `bitcoin-momentum-180d-vol-target`. No value was tuned: one value of each parameter is tested, once. The benchmark is the same as the parent's.

## The result expected, and what refutes it

Expected: a drawdown under 55%, a Sharpe ratio after costs above the parent's +1.16 on the same data, and from 2019 a Sharpe ratio above BTC-USD's.

Refuted if the drawdown is 55% or more, or if the Sharpe ratio after costs is not above the parent's on the same data. The deflated Sharpe ratio counts 11 trials, and the family's members are under the level or close to it, so a label of rejected is likely even if the thesis holds.

## The result

The test: `scripts/backtest.py crypto-momentum-180d-correction-capped-vol-target --family`, on Coinbase Exchange's daily BTC-USD and ETH-USD from 2016-01-19 to 2026-12-10 (3,979 periods). Idle cash earns the three-month bill rate, and the run pays the harness's costs. The returns are before UK tax. The rule was run once, with the values that the thesis gives.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.897 against the level of 0.95, over the family's 11 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.118% a period, and over BTC-USD alone −0.104%.

| Metric | This rule | `crypto-momentum-180d-correction-capped` | Buy and hold |
| --- | --- | --- | --- |
| A year | +32.7% | +57.9% | +59.4% |
| Volatility | 28.5% | 47.1% | 73.2% |
| Sharpe ratio | +1.05 | +1.16 | +0.97 |
| Sortino ratio | +1.58 | +1.77 | +1.43 |
| Max drawdown | −41.5% | −65.8% | −88.2% |
| Deflated Sharpe ratio | 0.897 | 0.945 | |
| Mean gross exposure | 34.1% | 49.7% | 100% |
| Turnover a period | 1.28% | 1.60% | |

Both rules' numbers are from the same run of the family, on the same data. Buy and hold holds BTC-USD from 2016-01-18 and buys ETH-USD at its listing with an equal share of the book (#1422).

**The thesis was refuted.** One of its two conditions failed:

- **The drawdown was 41.5%,** under the 55% that the thesis set, and 24 points less than the parent's. It has the same dates, 2018-01-13 to 2020-04-21. In the first quarter of 2018 the rule lost 7% against the parent's 30%, as the mechanism said: both coins were held at a peak of volatility, and the scale cut the book.
- **The Sharpe ratio after costs was +1.05,** below the parent's +1.16. So the scale cut more return than risk.

**Where the Sharpe ratio went.** The risk named in the thesis came true. Crypto volatility was high in the rally from late 2020, so the scale cut the book when the trend paid most. In the fourth quarter of 2020 the rule made 73% against the parent's 125%, and in the first quarter of 2021 54% against 121%. The return a year fell by 25 points, from +57.9% to +32.7%, and the volatility fell by 19 points, from 47.1% to 28.5%. The book's mean gross exposure fell from 49.7% to 34.1%, so a 40% target bound much more often than the thesis expected.

**After the source.** The harness splits at the end of Harvey et al.'s samples, 2017-12-31. From 2018, the Sharpe ratio is +0.59 against buy and hold's +0.53, but the mean excess is −0.059% a period, so the rule earns less than the coins, with less risk. From 2019, on the record's daily series, the rule's Sharpe ratio is +0.66 against buy and hold's +0.81 and the parent's +0.74. So the scale didn't fix the parent's weak years after 2018: it made them weaker.

## Its family's trials

This trial makes 11 in the family of `crypto-momentum`, so the 10 earlier members were rerun, on data to 2026-12-10. No verdict changed: all 11 members are rejected. The parent's deflated Sharpe ratio is 0.945.

## What it did without

- **A crypto sample in the source.** Harvey et al. test equities, bonds, credit, commodities and currencies, not crypto.
- **An independent test of the target.** The target of 40% and the window of 90 bars were taken from `bitcoin-momentum-180d-vol-target`, whose result was read first. A target that scales the book up as well as down would need leverage, which crypto venues don't give (`MARKET_MARGIN`).
- **An exponentially weighted volatility.** Harvey et al. use one. The interpreter has only a plain window.
- **Quoted crypto spreads.** The harness estimates these coins' spreads from daily ranges (#1175).
- **A cross-section with dead coins.** Both coins are survivors (#663), and they were chosen with that known.

## Literature issues opened

None. `docs/literature/impact-of-volatility-targeting.md` reviews Harvey et al. (2018), #2291 asks for a review of Goulding, Harvey and Mazzoleni (2023), and #1158 holds the review of Liu and Tsyvinski (2021).
