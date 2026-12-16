# Altcoins held after a three-week rally, measured hourly

Draw `draw-1216211828`: an explore draw for an hourly strategy in the crypto market. The draw suggested `XRP-USD`, `BITO`, `FIL-USD`, `XTZ-USD` and `EOS-USD`, from `coinbase-exchange` and `yahoo-finance`. No hourly unit holds XTZ-USD, EOS-USD or FIL-USD, and the registry's hourly crypto trend units hold BTC-USD and ETH-USD only. This thesis was written before any test.

## In brief

- **Claim:** Coinbase altcoins continue a strong three-week rise, so an hourly band on that rise beats holding them.
- **Rule:** Hold each of XRP, XTZ, EOS and FIL at a quarter of the book from a 504-hour return above 20% until it is at or below zero, else bills.
- **Result:** Sharpe −0.03 against buy and hold's +0.32 from 2019 to 2026, with a drawdown of 73% against 93%; rejected.

## The claim

Large Coinbase altcoins continue a strong three-week rise. Measured each hour, hold each of XRP-USD, XTZ-USD, EOS-USD and FIL-USD from the first hour that its return over the last 504 hours (three weeks) is above 20%, until its 504-hour return is at or below zero. This rule earns a higher Sharpe ratio after costs than holding the four coins all the time in equal shares.

## The mechanism

A coin has no cash flows to anchor its value. A large rise puts it in the news and on exchange lists of top movers, and retail buyers follow with a delay. That slow flow continues the rise for some weeks, the account of underreaction and feedback trading that Liu, Tsyvinski and Wu (2022) give for crypto momentum. The traders who lose to the rule are the late buyers who pay the continuation, and the holders who sell into the rally because the price looks high.

The band is there for costs. An hourly rule that flips on the sign of a return trades many times in a choppy market. `crypto-efficiency-trend-hourly` did that on BTC-USD and ETH-USD and lost all its capital. A wide entry line and a far exit line hold a position for weeks, so the rule trades a few times a year a coin.

There is a reason to expect little. These are small coins against BTC-USD and ETH-USD, and the source finds momentum only in coins above the median size. A rally in a small coin can end in a crash, and the exit line at zero gives back the whole rally before the rule sells.

## The sources

- Liu, Y., Tsyvinski, A. and Wu, X. (2022). "Common risk factors in cryptocurrency". *Journal of Finance* 77(2). Reviewed in `docs/literature/crypto-risk-factors.md`, from the NBER working paper of May 2019. This is the main source. Its sample is 2014 to 2018, and the review gives no day for the end of the data, so the spec gives the year 2018 as the sample end and 2019 as the publication. It finds a three-week momentum spread of 4.1% a week, with a t-statistic of 2.74, and only among coins above the median size. It is a cross-sectional long-short result with weekly bars and no costs. This rule is a long-only time-series version, measured hourly, and the 20% line and the exit at zero are this thesis's own choice.
- Moskowitz, T., Ooi, Y. H. and Pedersen, L. H. (2012). "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. It gives the form of the rule: hold an asset by the sign of its own past return.

**Hindsight.** I read the In brief sections of `crypto-range-breakout`, `crypto-range-breakout-channel`, `crypto-efficiency-trend-hourly` and `crypto-vol-managed-altcoins-hourly` before I wrote this. I didn't read any price of XTZ-USD, EOS-USD or FIL-USD. XRP-USD's 2019 to 2026 Sharpe ratio, +0.47, is in `crypto-vol-managed-altcoins-hourly`'s write-up, which I read.

## What the dependency graph says

None of the four coins has a ticker report in `docs/tickers/`. `registry/graphs/suggested-edges.json` holds no edge into a crypto ticker. The thesis uses no edge.

## The exact rule

- Tickers: `XRP-USD`, `XTZ-USD`, `EOS-USD` and `FIL-USD`, hourly bars from Coinbase Exchange, with the coinbase-advanced-us fees and range-estimated spreads.
- Condition (`when`): `band(return(price, window), open, close, hold) > $zero`, with `window: 504`, `open: 0.20`, `close: 0` and `hold: 2160`. A coin's long side opens when its 504-hour return is above 20%, and closes when that return is at or below zero, or 2,160 hours (90 days) after the last hour above 20%.
- Sizing: equal weights over the coins that pass, long only, each capped at a quarter of the book. The rest is in three-month bills.
- Parameters: one trial, not tuned.
- Benchmark: the default, 1/N of the four coins held long.

## The result expected, and what refutes it

- **Expected:** (1) a Sharpe ratio above the 1/N book's after costs; (2) a smaller drawdown than the 1/N book's, as the rule is out of each coin in long falls; (3) costs below a third of the Sharpe ratio before costs.
- **Refuted:** a Sharpe ratio at or below the 1/N book's after costs. Costs above a third of the gross Sharpe ratio refute the claim that the band makes an hourly trend affordable.

## The result

The test: `scripts/backtest.py crypto-altcoin-rally-band-hourly`, on Coinbase Exchange's hourly bars from 2019-02-22 to 2026-12-16 (68,514 hourly periods), with idle cash at the three-month bill rate, the coinbase-advanced-us fees, range-estimated spreads and UK tax. It is the first trial of its family.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.462 against the level 0.95, over 1 trial. StepM doesn't reject a zero alpha. The mean excess over the benchmark is −0.000035 a period after costs and tax. The drawdown, 73%, is over the cap of 50%.

**The thesis is refuted.** The benchmark that the verdict read is buy and hold, which buys each coin at its listing with an equal share and doesn't rebalance. The 1/N column rebalances each hour.

| Metric | This rule, net | Buy and hold | 1/N, reset hourly |
| --- | --- | --- | --- |
| A year | −6.4% | −9.5% | −33.6% |
| Volatility | 40.3% | 91.9% | |
| Sharpe ratio | −0.03 | +0.32 | −0.13 |
| Max drawdown | −73.3% | −93.0% | −98.5% |

- **(1) Sharpe ratio above the benchmark's: fails.** −0.03 against +0.32. The rule beats only the hourly-rebalanced 1/N book, which loses most of its value to rebalancing among four coins that fell.
- **(2) A smaller drawdown: holds,** 73% against 93%. The rule held a coin in 57% of hours, with a mean gross exposure of 26%, so this is mostly the cash it held.
- **(3) Costs below a third of the Sharpe ratio before costs: fails.** Costs take 93% of the Sharpe ratio before costs. The band didn't cut trading enough: turnover is 0.22% of the book an hour, about 19 times the book a year, in coins with wide range-estimated spreads.
- **After the source:** the whole span is after the source's sample end of 2018. The Sharpe ratio there is +0.04 against the benchmark's +0.36 on the harness's split.
- The mean excess over buy and hold at the same exposure is −0.000011 a period, so the timing added nothing over holding a quarter of the coins.

## What it had to do without

- **Quoted spreads.** The coins' spreads are range-estimated from each hour's high and low (#1175). The estimate is widest in the volatile hours just after a rally, when the rule buys. Real quoted spreads may be smaller, but costs would have to fall by far more than half to lift the Sharpe ratio to buy and hold's.
- **Few, short histories.** FIL-USD starts in December 2020, and XTZ-USD in August 2019. XRP-USD has a run of 21,413 equal closes, Coinbase's suspension of XRP from January 2021 to July 2023, so the rule held it in none of that span.
- **No large-coin universe.** The source finds momentum only in coins above the median size. Four Coinbase altcoins, chosen by the draw, are not that universe.

## Literature issues

None opened. Both sources are reviewed in `docs/literature/`.
