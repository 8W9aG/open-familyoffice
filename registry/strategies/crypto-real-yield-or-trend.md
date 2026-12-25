# BTC and ETH unless the real yield rises and the coin's trend is down

Draw `draw-1205003201`: a revise draw for `crypto-real-yield-falling` (`strategies`, `crypto`, `monthly`). `crypto-real-yield-falling` and `crypto-real-yield-shock` stay published unchanged. This thesis is committed before any test.

## In brief

- **Claim:** A rising real yield hurts crypto only when the coin's own trend confirms it, so step aside only then.
- **Rule:** At the start of each month, hold each of BTC-USD and ETH-USD unless the 10-year TIPS yield is above its value 126 days before and the coin is below its 304-day mean, else bills.
- **Result:** Sharpe +1.09 against 1/N's +0.95 from 2016 to 2026, with a drawdown of 74% against 89%; candidate.

## What failed in the family

- **`crypto-real-yield-falling`** held BTC-USD and ETH-USD only in months after the 10-year TIPS yield (`DFII10`) fell over 21 daily values. Its sign was wrong: the coins earned more after a small rise in the real yield than after a fall. The gate switched about every second month, and it missed most of 2017 and 2023. It was right only in the two bear markets, 2018 and 2022.
- **`crypto-real-yield-shock`** held the coins unless the real yield was more than 0.5 points above its value 126 daily values before. It kept the bull years, but its excess over 1/N was zero. It missed 2018, because the real yield never rose by 0.5 points over six months then. It held bills for most of 2023 while the coins rallied, because the real yield kept rising while the coins recovered.

So a real-yield gate alone was either too noisy (21 values) or too blunt (0.5 points). In both trials the gate was wrong when the coins rose while the real yield rose.

## The claim

A rise in the real yield hurts crypto only when the coin's own price confirms it. So hold each coin unless two things are both true: the real yield is higher than 126 daily values before, and the coin's close is below its mean over the last 304 daily bars (Faber's 10 months). Hold bills for that coin's half of the book only then. This exit should catch both 2018 and 2022, when the real yield rose and the coins fell, and keep the coins in 2023, when the real yield rose but the coins went up.

## The mechanism

As in `crypto-real-yield-falling`: crypto pays no cash flow, so a higher real discount rate makes its distant demand worth less today, and raises what a holder gives up. But Karau (2021) finds that a Fed tightening can raise bitcoin's price, so the real yield alone does not tell when the discount-rate effect wins. The coin's trend tells whether sellers are winning. A falling trend with a rising real yield is a tightening cycle that is draining demand. A rising trend with a rising real yield is demand that outweighs the rate. The losers are holders who keep crypto through a tightening cycle that the market already prices as bad for it.

The rule is the same as `crypto-dollar-falling-or-trend`, with the real yield in place of the dollar, and close to `crypto-faber-10m`, which exits on the trend alone. Faber's filter exits whenever the trend breaks. This rule exits only when the real yield also rises, so it should switch less and keep the coins through dips in easing cycles.

## The sources

- The family's two runs and their write-ups, which this revision addresses.
- Karau, S. (2021). Monetary policy and Bitcoin. Deutsche Bundesbank Discussion Paper No 41/2021 (#1735). It tests no trading rule.
- Faber, M. (2013). A Quantitative Approach to Tactical Asset Allocation, for the 10-month mean, as `crypto-faber-10m` uses it (304 daily bars, because coins trade every day).
- No source tests this combined rule, so the spec gets no `source`, and the backtest is not split at a source's date.
- The 126-value window is the one that `crypto-real-yield-shock` used. The limit is 0, so any rise counts. The 304-bar mean is `crypto-faber-10m`'s. All are fixed before the test, with no sweep.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Coinbase Exchange.
- Dataset: `fred` / `DFII10`, read at each bar as its last value visible then.
- Horizon: `monthly`.
- Parameters: `lookback: 126`, `zero: 0`, `window: 304`, `half: 0.5`.
- Score: `price`.
- When: `DFII10 − lag(DFII10, lookback) ≤ zero` or `price > mean(price, window)`, for each coin.
- Sizing: `weights: equal`, `side: long`, `cap: half`, so each coin has half the book when its gate is open, and that half is in bills when it is closed.
- Benchmark: `1/N` buy-and-hold of the two coins (the default).
- `family: crypto-real-yield-falling`.

## The result expected, and what refutes it

- **Expected:** the gate holds each coin most months, and holds bills for much of 2018 and 2022. A net Sharpe ratio above 1/N buy-and-hold and above `crypto-real-yield-shock`'s +1.02, a maximum drawdown smaller than 1/N's, and a positive mean excess over 1/N.
- **Refuted:** a net Sharpe ratio at or below 1/N buy-and-hold, a verdict of `rejected`, or a result no better than `crypto-faber-10m`'s trend filter alone (Sharpe +0.80, drawdown 63%) in both the Sharpe ratio and the drawdown. In that last case the real yield adds nothing to the trend. If the gain comes from only one of 2018 and 2022, that is one episode, not a rule, and the write-up reports it.

## The test

`uv run python scripts/backtest.py crypto-real-yield-or-trend`, on Coinbase Exchange's daily bars from 2016-06-02 to 2026-12-04 (3,838 periods), after the harness's estimated costs and before UK tax. The test starts in 2016, not 2015, because the 304-bar mean needs ten months of each coin. The real yield is read as known at each bar. It is the third trial in the family, so the deflated Sharpe ratio counts three trials.

## The result

| | Strategy, net | BTC-USD bought and held | 1/N of BTC and ETH |
| --- | --- | --- | --- |
| Return a year | +60.5% | +54.0% | +52.1% |
| Sharpe ratio | +1.04 | +0.92 | +0.94 |
| Maximum drawdown | −73.7% | −90.7% | −88.7% |

The verdict is **candidate**. The deflated Sharpe ratio is 0.992, over the level of 0.95, over three trials. StepM does not reject a zero alpha, and the mean excess over the benchmark after costs and tax is −0.03% a period. The rule holds a coin 79% of the time, with a mean gross exposure of 73%. Estimated costs take 5% of the Sharpe ratio before costs, within Carver's limit of a third, against 71% and 80% for the family's earlier trials.

**The thesis held in part.** The net Sharpe ratio is +1.04, above 1/N's +0.94 and `crypto-real-yield-shock`'s +1.02, and the maximum drawdown is 74%, 15 points smaller than 1/N's. Its Sharpe ratio is above `crypto-faber-10m`'s +0.80, although its drawdown is larger than that rule's 63%, so the real yield adds something to the trend by this test's refutation clause. But the mean excess over 1/N is below zero, so the expected positive excess did not appear. The higher Sharpe ratio comes from less risk, not more return over the benchmark. Year by year, with the share of days in which the whole book was in bills:

| Year | Strategy | 1/N | All in bills |
| --- | --- | --- | --- |
| 2017 | +1441% | +3294% | 1% |
| 2018 | −61% | −80% | 58% |
| 2019 | +46% | +38% | 17% |
| 2022 | −36% | −67% | 82% |
| 2023 | +46% | +108% | 17% |
| 2024 | +80% | +70% | 1% |
| 2026 | −47% | −51% | 47% |

- **Both bear markets:** unlike `crypto-real-yield-shock`, the rule left the coins for most of 2018 as well as 2022. So the gain is not one episode.
- **2023:** the rule held bills at the start of 2023, when the real yield was still rising and both coins were below their means. It missed much of the year's rally, but less than `crypto-real-yield-shock`, which lost 3% that year.
- **2017:** the rule held the coins almost all year, but it rebalanced to equal halves each month, while 1/N let ETH grow to most of its book. Most of the shortfall that year comes from that, not from the gate.

The spec has no `source`, so there is no `after the source` check.

The family's third trial does not change an earlier verdict. Over three trials, `crypto-real-yield-shock`'s deflated Sharpe ratio is 0.994 (candidate) and `crypto-real-yield-falling`'s is 0.787 (rejected).

## What it had to do without

- Two coins, both survivors. The prices start in 2015 and the mean needs ten months, so the test has only three tightening cycles (2018, 2022, 2023).
- Spreads estimated from each bar's range (#1175), not quoted spreads. They take only 5% of the Sharpe ratio here, because the gate switches rarely.
- One window of 126 values, one limit of 0 and one mean of 304 bars, fixed before the test, with no sweep.

## Datasets that would make it better

Quoted bid-ask spreads for BTC and ETH (`coinbase-crypto-orderbook`, under `wanted`), at medium impact. Costs take little of this rule's Sharpe ratio, so quoted spreads would change it less than for the family's first trial.

## Literature issues opened

None. Karau (2021) is #1735 already. Faber (2013) is #1185 already. This revision cites no new source.
