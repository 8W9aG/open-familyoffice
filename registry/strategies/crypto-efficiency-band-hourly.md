# Crypto efficiency trend with an exit band, hourly

Draw `draw-1212075122`: a revise draw for an hourly strategy in the crypto market. It revises `crypto-efficiency-trend-hourly`, so it is a new trial in that family. This thesis was written before any test.

## In brief

- **Claim:** Opening hourly Bitcoin and Ether trend positions on a clean trend and closing them only when the trend turns cuts trading enough for the trend to beat its fees.
- **Rule:** Each coin holds a half sleeve from when its signed 504-hour efficiency ratio passes 0.07 until its 504-hour return falls to 0, else bills.
- **Result:** Sharpe +0.92 against buy and hold's +0.94 from 2015 to 2026, with a drawdown of 49% against 91%; rejected.

## What failed in the unit that it revises

`crypto-efficiency-trend-hourly` held each of `BTC-USD` and `ETH-USD` in a half sleeve while its 504-hour return was above 0 and its 504-hour Kaufman efficiency ratio was above 0.07. It was rejected: net Sharpe −0.89 against 1/N's +0.85. Its write-up found two causes:

1. **Chatter at the line.** The rule entered and exited at the same line, `ER = 0.07`. So it made 1,111 round trips with a median hold of 4 hours. The mean gross gain of a trade (+1.00% on `BTC-USD`, +1.08% on `ETH-USD`) was less than the 1.80% round-trip taker fee of `coinbase-advanced-us`. Costs took 171% of the gross Sharpe.
2. **The filter dropped good hours.** Uptrends with `ER <= 0.07` still earned a conditional gross Sharpe of about +1.2 in both coins. The hard filter lost them.

The write-up asked for hysteresis. This revision gives it.

## The claim

A position that opens only on a clean uptrend and closes only when the trend turns down makes far fewer trades than the same filter used at one line. Each trade then lasts long enough for its gross gain to pay the fee. So the gross trend signal on hourly Bitcoin and Ether survives Coinbase's fees, and the net Sharpe beats 1/N's.

## The mechanism

- **Why the trend earns.** Crypto has no cash flows to anchor its value, so investors learn from past prices and from flows, and returns trend over one to four weeks (Liu, Tsyvinski and Wu, 2022; Detzel et al., 2021). The unit that this revises measured it: on the same bars, an uptrend of 504 hours earned a gross Sharpe of +1.36 on `BTC-USD` and +0.98 on `ETH-USD`, and a downtrend earned about 0.
- **Why the band cuts trades.** Kaufman's efficiency ratio is high when the price moves in one direction and low when noise dominates (Kaufman, 2019). Here it decides only the entry. After the entry, the position stays through noisy uptrend hours, which the earlier test found still pay. It closes only when the 504-hour return is at or below 0. To enter again, the signed ratio must go from 0 or below to above 0.07. A random wander about one line can't do that each hour.
- **Why less trading pays more net.** Gârleanu and Pedersen (2013) show that with trading costs, a trader must give less weight to fast signals and trade less often than the signal changes. A no-trade band is the form of that result for a cost that is a fixed share of each trade.
- **Who loses.** Short-term traders who buy and sell each hourly cross of a trend line, and holders who sit through crypto's falls of 70% to 90%.

## The sources

- **Kaufman, P. J. (2019).** *Trading Systems and Methods*, Sixth Edition, John Wiley & Sons, Chapter 1 (`docs/literature/kaufman-trading-systems.md`, #506). This is the main source. It was published in 2019, and the open excerpt states no sample end. So the spec records `published: 2019` and no `sample_end`, as the unit that this revises did.
- **Gârleanu, N. and Pedersen, L. H. (2013).** Dynamic trading with predictable returns and transaction costs. *The Journal of Finance* 68(6), 2309–2340 (`docs/literature/dynamic-trading-transaction-costs.md`, #632).
- **Liu, Y., Tsyvinski, A. and Wu, X. (2022).** Common risk factors in cryptocurrency. *The Journal of Finance* 77(2), 1133–1172 (`docs/literature/crypto-risk-factors.md`).
- **Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021).** Learning and predictability via technical analysis: evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137 (#1064).
- **The rejected unit's own write-up** (`registry/strategies/crypto-efficiency-trend-hourly.md`). Its decomposition of gross returns is a result found on the same data before this test. So the idea carries hindsight, and it is counted as a trial in the same family.

## What the dependency graph says

Neither `BTC-USD` nor `ETH-USD` has a research report in `docs/tickers/`, so no section 4 gives the series that predict them. The rule reads only each coin's own price. It uses no edge of the dependency graph, and it neither agrees nor disagrees with one.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, hourly bars from Coinbase Exchange, with `coinbase-advanced-us` fees and the range-estimated spread (#1175).
- **Signed efficiency:** the 504-hour efficiency ratio with the sign of the 504-hour return, `ratio(efficiency(price, window), difference(gt(return(price, window), $zero), lt(return(price, window), $zero)))`. The divisor is +1 in an uptrend and −1 in a downtrend, so the ratio is the efficiency times that sign. It runs from −1 to +1.
- **The band:** `band(signed efficiency, open, close, hold)`, with `open: 0.07`, `close: 0` and `hold: 504`.
  - A coin opens long when its signed efficiency is above 0.07, the same line as in the unit that this revises (about 1.57 times the random-walk value 1/√504).
  - It stays long until its signed efficiency is at or below 0, which is when its 504-hour return is at or below 0.
  - `hold: 504` is how far back the band reads for the last opening. A position also closes when no hour of the last 504 had a signed efficiency above 0.07. So a trend that has not been clean for three weeks is dropped. 504 is the window of the signal, so it adds no new number.
- **When:** `band(...) > $zero`. The band's short side is not traded.
- **Sizing:** `weights: equal`, `side: long`, `cap: half`. Each coin has its own 50% sleeve. The rest earns three-month bills (`DTB3`).
- **Benchmark:** 1/N of the two coins, held long.
- **Parameters:** `window: 504`, `zero: 0`, `open: 0.07`, `close: 0`, `hold: 504`, `half: 0.5`. None were tuned on the data.

## The result expected, and what refutes it

**Expected:** far fewer round trips than the 1,111 of the unit that this revises, a median hold of days, not hours, and a mean gross gain a trade above the fee and spread. The net Sharpe should be above 1/N's over the whole sample and after 2019, with a smaller drawdown than 1/N's.

**Refuted if any of these is true:**

- The net Sharpe is not above 1/N's, or the deflated Sharpe ratio, StepM or the after-the-source check fails.
- Costs still take more than one third of the gross Sharpe (the trading-speed check fails).
- The band does not cut the count of trades well below that of the unit that this revises.

## The result

Tested once, with the rest of its family, on Coinbase Exchange hourly bars from `2015-01-22` to `2026-12-12` (`104,213` hourly periods; `ETH-USD` from `2016-05-23`), with `coinbase-advanced-us` fees, the range-estimated spread, UK tax and `DTB3` on idle cash (`backtests/crypto-efficiency-band-hourly.json`).

**Verdict: `rejected`.** The family now has 2 trials. The deflated Sharpe ratio is `0.637` against `0.95`. StepM does not reject a zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is `−0.000042` a period. The look-ahead oracle, the position check (`34.8%` mean gross exposure), tax, survivorship and regulated venues pass. The trading-speed check passes: costs take `31%` of the gross Sharpe, within Carver's one third. The benchmark that the verdict reads is buy and hold, which buys each coin at its listing with an equal share of the book (#1422).

| Metric | Strategy, net | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Total return | +4,745.9% | +20,151.4% | — |
| Return a year | +38.6% | +56.3% | +40.1% |
| Volatility | 43.2% | 78.0% | — |
| Sharpe ratio | +0.92 | +0.94 | +0.80 |
| Sortino ratio | +1.27 | +1.32 | — |
| Max drawdown | −49.2% | −90.7% | −90.2% |

Against the unit that it revises, rerun on the same day and data (`backtests/crypto-efficiency-trend-hourly.json`; its write-up's −0.89 is from an older harness, and the current record gives −1.31):

| | `crypto-efficiency-trend-hourly` | This unit |
| --- | --- | --- |
| Net Sharpe | −1.31 | +0.92 |
| Max drawdown | −99.9% | −49.2% |
| Spells in the market (record) | 591 | 74 |
| Median spell | 5 hours | 552 hours |
| Turnover a bar | 1.02% | 0.21% |
| Costs as a share of gross Sharpe | 186% | 31% |
| Time in the market | 30.9% | 46.6% |

A check outside the harness, on the same cached bars with the bar delay ignored, counts the trades of each coin. `BTC-USD` made 77 entries (565 under the old rule), with a median hold of 504 hours and a mean gross gain a trade of +8.96% (+1.00% before). `ETH-USD` made 65 entries (539 before), with a median hold of 481 hours and a mean gross gain of +17.8% (+1.28% before). So the median hold is about the length of the band's `hold`: many positions close because no hour of the last three weeks was above 0.07, not because the trend turned down.

- **After the source (#1342):** split at the end of 2019, the year Kaufman (2019) was published. Before, the net Sharpe was `+1.30` against the benchmark's `+1.17` (`43,317` periods). After, it was `+0.67` against `+0.79` (`60,896` periods), with a mean excess of `−0.003%` a period. The `after the source` check fails. So the unit beat buy and hold only before the source.
- **In the market:** in its `48,571` hours in the market, the unit earned `+0.010%` an hour against buy and hold's `+0.017%`. The null of random exposure gives a p-value of `0.079`, above `0.05`, so the unit is not a candidate for the shared pool.

**Did the thesis hold?** In part. The band did what it was for: it cut trades by about seven to eight times, held positions for weeks, and brought costs from 186% to 31% of the gross Sharpe. It also halved buy and hold's drawdown at about the same Sharpe. But the claim was a net Sharpe above the benchmark's, and after 2019 too. That failed: +0.92 against +0.94 over the whole sample, and +0.67 against +0.79 after 2019. The DSR, StepM and the mean excess fail. The unit is a cheaper way to hold crypto with less drawdown, not a source of excess return. Its sleeves are in bills more than half the time, so its return a year is below buy and hold's.

## What the test had to do without

- **Quoted spreads (#1175):** the harness charges a spread estimated from each bar's range. The band enters in fast hours, when the range is wide, so the estimate may overcharge it.
- **A lower fee tier:** `coinbase-advanced-us` charges the Intro taker fee of 0.90% a side. With 74 spells, the fee is no longer the main cost of the rule.
- **A longer hourly history of more coins:** only `BTC-USD` and `ETH-USD` have regulated Coinbase hourly bars over many years in the registry.

## Wanted datasets

- `crypto-quoted-spreads` (Kaiko / Coinbase Advanced, paid, medium impact), under `wanted` in the YAML: quoted hourly spreads for both coins, in place of the range estimate.

## Literature issues

None opened. Every source is already covered: Kaufman (2019) in `docs/literature/kaufman-trading-systems.md` (#506), Gârleanu and Pedersen (2013) in `docs/literature/dynamic-trading-transaction-costs.md` (#632), Liu, Tsyvinski and Wu (2022) in `docs/literature/crypto-risk-factors.md`, and Detzel et al. (2021) in the open issue #1064.
