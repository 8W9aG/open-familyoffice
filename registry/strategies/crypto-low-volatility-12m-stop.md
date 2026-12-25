# The four calmest of the coins Coinbase listed by 2019, chosen once a year, with a 5% monthly stop-loss

## In brief

- **Claim:** A stop-loss of about 5% raises the Sharpe ratio of Kaya and Mostowfi's 12-month low-volatility portfolio (Section 3, Figure 2).
- **Rule:** `crypto-low-volatility-12m`, but a coin is sold for the rest of the month once its close is more than 5% below its close at the month's first tick, and bought again at the next month's.
- **Result:** Sharpe +0.13 against 1/N's +0.60, a return of −5.3% a year, 2017 to 2026; rejected.

## The claim

The paper tests stop-loss levels from 0 to 25% for a 12-month look-back, with 3 and 9 coins. With 3 coins, the Sharpe ratio peaks with a stop near 5%, and a stop above about 10% does worse than none. With a stop near 5%, the 3-coin portfolio's maximum drawdown falls to about 40%, from 75% to 95% with no stop. So the claim is that the same stop on `crypto-low-volatility-12m` raises its Sharpe ratio and cuts its drawdown (#2470).

## The mechanism

A stop-loss cuts a holding after a fall, so it keeps the book out of the rest of a crash. It helps when falls run on within a month, as in a momentum market, and it hurts when they reverse, because it sells at the low and buys back higher.

## The sources

- **Main source:** Kaya, Orçun and Mostowfi, Mehdi, "Low-volatility strategies for highly liquid cryptocurrencies", *Finance Research Letters* 46, article 102422, 2022 (doi:10.1016/j.frl.2021.102422), Section 3 and Figure 2. The review is `docs/literature/kaya-mostowfi-low-volatility-crypto.md` (#2420).
- **Cautions from the review:** the 5% level is read from one figure and was chosen on the paper's sample. The best level differs between 3 coins (5%) and 9 coins (10%). Equation 1 states the rule backwards ("sell if" the return is above S), but the text calls it a stop-loss, so this rule sells on a loss.

## The exact rule

- **Universe, signal and book:** as `crypto-low-volatility-12m`: the four coins with the lowest 365-day volatility on the first tick of each calendar year, in equal shares, long only, held for the year.
- **Stop-loss:** each day, a held coin is not held when its lowest close since the month's first tick is 5% or more below its close on that tick: `scale: gt(period_min(ratio(price, period_first(price, month)), month), $floor)` with `floor: 0.95`. The close on the month's first tick is the price that the book bought or rebalanced at. The coin comes back at the next month's first tick, when the block starts again.
- **The stopped share stays in cash.** `scale` acts after `top`, so the fifth-calmest coin doesn't take the place of a stopped coin. Cash earns the bill rate.
- **Horizon: daily,** so that the stop is checked each day. So the book restores equal shares among its held coins each day, which `crypto-low-volatility-12m` does only monthly. That is a cost that the paper's rule may not have.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin. Each stop and each buy-back pays them, as in the paper.
- **Benchmark:** 1/N of the 14 coins, as listed.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above both 1/N's and `crypto-low-volatility-12m`'s after costs, and a smaller drawdown than either. A mean excess over 1/N above 0 after 2021-06-30.
- **Refuted:** a Sharpe ratio at or below 1/N's, or at or below `crypto-low-volatility-12m`'s, or a drawdown no smaller.

## The result

The test: `scripts/backtest.py crypto-low-volatility-12m-stop`, on Coinbase Exchange's daily bars of the 14 coins from 2017-01-02 to 2026-12-09 (3,629 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. This is the family's third trial of three.

| | The strategy, net | BTC-USD, ETH-USD and LTC-USD bought and held | 1/N of the listed coins |
| --- | --- | --- | --- |
| Total return | −22.8% | +7,936% | |
| A year | −2.6% | +55.5% | +18.3% |
| Volatility, a year | 56.2% | 84.2% | |
| Sharpe ratio | +0.19 | +0.92 | +0.59 |
| Largest drawdown | 93% | 92% | 93% |

**The verdict is rejected.**

| Check | Passed | Reason |
| --- | --- | --- |
| look-ahead oracle | yes | the harness caught its planted look-ahead oracle |
| deflated Sharpe ratio | no | DSR 0.256 against the level 0.95, over 3 trials |
| StepM | no | at a family-wise error of 10%, it does not reject a zero alpha |
| excess after costs and tax | no | its mean excess over the benchmark is −0.187% a period |
| position | yes | its mean gross exposure is 54.5% |

- **Costs, turnover and use of capital.** Costs come to 640% of the starting capital over the run, though the book ends below its start, and the book turns over 5.0% of itself a day, nine times `crypto-low-volatility-12m`'s rate. Costs take 70% of its Sharpe ratio before costs, over Carver's limit of a third. It is in the market in 71% of periods, with a mean gross exposure of 54.5% and a capital efficiency of 0.19. The deflated Sharpe ratio is 0.256 over the family's 3 trials.
- **Signal before costs.** The record gives no hit rate for a ranked book. Its Sharpe ratio before costs is about +0.63, still below the same book with no stop (+0.76 before costs). So the stop loses before costs too, and the costs make it worse.
- **How often the stop fires.** A replay from the cached closes (not the harness's record) puts a fall of 5% within the month in about two thirds of the coin-months from 2018. So the book sits mostly in cash, sells after a fall, and buys back at the next month's start, after any rebound.
- **After the source.** After 2021-06-30 the Sharpe ratio was −0.51 against 1/N's +0.23 (1,988 periods), with a mean excess of −0.104% a period. Up to that date it was +0.86 against 1/N's +1.55 (1,641 periods), with a mean excess of −0.277% a period. It lost to 1/N both inside the paper's sample and after it.
- **Drawdown.** The largest drawdown is 93%, not the paper's "about 40%". The stop limits a coin's loss within one month, not the book's loss across months.
- **Factors.** The Carhart alpha is 0.08 a year (standard error 0.18) with a market loading of 0.47. The factors explain 4% of the variance.
- **Warnings.** The lower tail exponent is 2.07, so the kurtosis-based errors may not hold. The run covers the Covid crash but no earlier crisis.

**The thesis is refuted.** The stop lowers the Sharpe ratio from +0.71 to +0.19 and doesn't cut the drawdown. In this universe a 5% monthly fall is the usual case, not a rare one, so a 5% stop trades away most of the book's time in the market. The daily rebalance adds costs that the paper's rule may not have, but the stop loses before costs as well.

## What it had to do without

- **The paper's exact stop.** Equation 1 states the rule backwards, and the paper doesn't say whether it checks the stop on daily closes or within the day. The rule uses daily closes.
- **A monthly rebalance with a daily stop.** The harness acts once in each period of the horizon, so a daily stop needs a daily horizon, and with it a daily rebalance among the held coins.
- **Market values** and **quoted spreads**, as for the family's root.

## Literature issues opened

- Issue #2420: Kaya and Mostowfi (2022), the main source.
