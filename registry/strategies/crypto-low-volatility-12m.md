# The four calmest of the coins Coinbase listed by 2019, chosen once a year

## In brief

- **Claim:** With a 12-month look-back and a 12-month holding period, the calmest of the liquid coins earn more for their risk than the average coin (Kaya and Mostowfi, Table 1).
- **Rule:** On the first tick of each calendar year, hold in equal shares the four of 14 coins with the lowest 365-day volatility, and keep them all year. Long only.
- **Result:** Sharpe +0.73 against 1/N's +0.60 and BTC-USD's +0.75, 2017 to 2026, but a mean excess over 1/N below zero; rejected.

## The claim

This is a revision of `crypto-low-volatility-monthly` (#2470). That unit uses a 180-day look-back and a one-month holding period, which Table 1 of the paper puts among its weakest settings: 0.045 a month (t = 1.09) with 3 coins. The paper's best setting is a 12-month look-back and a 12-month holding period: 0.097 a month (t = 1.93) with 3 coins, and 0.087 (t = 1.90) with 5. So the claim is that the same 14 coins, ranked on a year of volatility and held for a year, beat 1/N by more than the monthly rule does.

## The mechanism

The same as the family's root: demand for leverage and for lottery-like payoffs bids up the volatile coins, so the calm coins earn more for their risk. A year of volatility is a steadier measure than six months, and a year's holding period trades less. Against it: the calmest coins are also the largest, so the rule may be a size tilt (`crypto-low-volatility-monthly.md`, *The mechanism*).

## The sources

- **Main source:** Kaya, Orçun and Mostowfi, Mehdi, "Low-volatility strategies for highly liquid cryptocurrencies", *Finance Research Letters* 46, article 102422, 2022 (doi:10.1016/j.frl.2021.102422). Table 1 gives the long portfolio's mean monthly return for each look-back J and holding period K. The review is `docs/literature/kaya-mostowfi-low-volatility-crypto.md` (#2420).
- **A caution from the review:** the paper chose J = 12 and K = 12 as the best of 160 or more settings on its own sample, January 2017 to June 2021, with no correction for the search. Only four or five 12-month holding periods fit in that sample.

## The exact rule

- **Universe:** the 14 coins of the family's root, unchanged: ALGO, BCH, BTC, DASH, EOS, ETC, ETH, LINK, LTC, OXT, REP, XLM, XTZ and ZRX, each against the US dollar on Coinbase Exchange.
- **Signal:** each coin's standard deviation of daily changes over the last 365 daily bars (twelve months: crypto trades every day), read on the first tick of the calendar year with `period_first(..., year)`. That tick reads the bar of 31 December.
- **Book:** the four coins with the lowest volatility, in equal shares, long only. Four is the root's count, so the only changes from the root are the look-back and the holding period. A coin is ranked only when it has 366 bars on the year's first tick, else it waits for the next year. Until more than four coins can be ranked, the book holds every coin that can.
- **Holding:** a calendar year. The blocks start in January because the paper doesn't say when its first holding period starts, and January is the only start that isn't a free choice. The book restores equal shares at each month's first tick (`horizon: monthly`), as a mean monthly return of an equal-weighted portfolio implies.
- **No stop-loss.** `crypto-low-volatility-12m-stop` adds the paper's stop-loss.
- **Costs:** Coinbase Advanced's fees, with the harness's spread estimate for each coin.
- **Benchmark:** 1/N of the 14 coins, as listed.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above 1/N's after costs over the whole run, and a mean excess over 1/N above 0 after 2021-06-30, the paper's sample end.
- **Refuted:** a Sharpe ratio at or below 1/N's, a mean excess at or below 0, or an edge only up to 2021-06-30.

## The result

The test: `scripts/backtest.py crypto-low-volatility-12m`, on Coinbase Exchange's daily bars of the 14 coins from 2017-01-02 to 2026-12-09 (3,629 periods). Idle cash earns the three-month bill rate (`DTB3`). Fills pay the harness's costs. The returns are before UK tax. This is the family's second trial of three.

| | The strategy, net | BTC-USD, ETH-USD and LTC-USD bought and held | 1/N of the listed coins |
| --- | --- | --- | --- |
| Total return | +1,390% | +7,936% | |
| A year | +31.3% | +55.5% | +18.3% |
| Volatility, a year | 80.7% | 84.2% | |
| Sharpe ratio | +0.71 | +0.92 | +0.59 |
| Largest drawdown | 90% | 92% | 93% |

**The verdict is rejected.**

| Check | Passed | Reason |
| --- | --- | --- |
| look-ahead oracle | yes | the harness caught its planted look-ahead oracle |
| deflated Sharpe ratio | no | DSR 0.840 against the level 0.95, over 3 trials |
| StepM | no | at a family-wise error of 10%, it does not reject a zero alpha |
| excess after costs and tax | no | its mean excess over the benchmark is −0.068% a period |
| position | yes | its mean gross exposure is 99.5% |

- **Costs, turnover and use of capital.** Costs come to 583% of the starting capital over the run, in money that the book had grown to, and the book turns over 0.54% of itself a day. Costs take 6% of its Sharpe ratio before costs, within Carver's limit of a third, so the signal fails before costs, not because of them. It is in the market every period, with a mean gross exposure of 99.5% and a capital efficiency of 0.58. The deflated Sharpe ratio is 0.840 over the family's 3 trials.
- **Signal before costs.** A ranked book has no single trade to count, so the record gives no hit rate. Its Sharpe ratio before costs is about +0.76, still below buy and hold's.
- **After the source.** After 2021-06-30 the Sharpe ratio was +0.25 against 1/N's +0.23 (1,988 periods), with a mean excess of +0.005% a period. Up to that date it was +1.19 against 1/N's +1.55 (1,641 periods), with a mean excess of −0.126% a period. So the rule lost to 1/N inside the paper's own sample, and roughly matched it after.
- **What it held.** A replay of the ranking from the cached closes (not the harness's record): bitcoin alone in 2017, bitcoin, ether and litecoin in 2018, and from 2019 bitcoin and ether nearly every year with two of LTC, BCH, ZRX, ETC, EOS, REP, XLM, DASH and OXT. A coin chosen in January for being calm can then fall all year: the book has no way out until the next January.
- **Factors.** The Carhart alpha is 0.46 a year (standard error 0.24) with a market loading of 1.14 and an SMB loading of +0.50. The factors explain 9% of the variance.
- **Warnings.** The lower tail exponent is 2.87, so the kurtosis-based errors may not hold. The run covers the Covid crash but no earlier crisis. Buy and hold holds BTC, ETH and LTC only, as the other coins list later.

**The thesis is refuted.** The Sharpe ratio is above 1/N's, but the mean excess over 1/N after costs is below zero, and the deflated Sharpe ratio fails. The paper's best setting does worse here than the family's root (Sharpe +1.16), whose monthly ranking the paper rates among its weakest. The root's run also starts a year earlier, in 2016, and its 2017 return came from holding ether and litecoin, which this rule could not rank until 2018. That explains part of the gap, but not the loss to 1/N inside the paper's sample.

## What it had to do without

- **Market values.** As for the root: no registered dataset gives a coin's market value, so the rule can't tell volatility from size (the root's `wanted`).
- **The paper's start of the holding period.** The paper doesn't say it. The rule takes January.
- **Spreads.** Each coin's spread is the harness's estimate from daily ranges.

## Literature issues opened

- Issue #2420: Kaya and Mostowfi (2022), the main source.
