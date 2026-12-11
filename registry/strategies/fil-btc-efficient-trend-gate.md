# Filecoin while bitcoin and Filecoin trend up and Filecoin's trend is efficient

Draw `draw-1211032016`: a revise draw for a daily strategy in the crypto market, on `fil-btc-own-trend-gate`. This is a new trial in the family `fil-btc-trend-gate`. This thesis was written before any test.

## The claim

Each day, hold FIL-USD only while three conditions are true: BTC-USD's close is above the mean of its last 50 daily closes, FIL-USD's close is above the mean of its last 50 daily closes, and Kaufman's efficiency ratio of FIL-USD over its last 50 daily closes is above 0.28. Hold bills otherwise. This rule earns more after costs than holding FIL-USD and than `fil-btc-own-trend-gate`, and its drawdown is clearly smaller than the coin's.

## What failed in the unit it revises

`fil-btc-own-trend-gate` held FIL-USD while bitcoin and Filecoin both closed above their 50-day means. Its Sharpe ratio was +0.08 against the coin's -0.10, its drawdown was 97.4% against 99.8%, and it was rejected. Two things failed:

- On its days in the coin, it earned 0.16% a day less than the coin. Its write-up gave a likely cause, not tested: in Filecoin's long decline, the coin's rallies above its 50-day mean faded soon after the gate opened, so the gate had many false starts.
- Costs took 80% of its Sharpe ratio before costs. The coin's close crossed its own mean often, so the book switched on noise.

This revision adds a third condition that reads how clean the coin's recent move is. A close above the mean after a noisy, choppy path gives a low efficiency ratio, and the book stays in bills. A close above the mean after a steady rise gives a high ratio, and the book holds the coin. So the gate opens on fewer false starts, and the book switches less often.

## The mechanism

Kaufman (2019) defines the efficiency ratio as the net change over a window divided by the sum of the absolute one-bar changes. He states that trend rules do better when noise is low, and that a trend system is more profitable with less noise. Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which holders of an asset with hard-to-value fundamentals learn its value slowly from past prices, so that the price over its moving average forecasts returns. A steady rise is the path that slow learning gives. A choppy jump above the mean, such as a short squeeze or a news spike in a thin altcoin, is not, and it fades.

The holders who buy the coin's noisy spikes, and sell it into the next fall, lose to the rule.

## The sources

- Kaufman, P. J. (2019). *Trading Systems and Methods*, sixth edition. Wiley ([review](../../docs/literature/kaufman-trading-systems.md)). It gives the efficiency ratio (Chapter 1, pp. 9–10) and the claim that trend rules do better at low noise (p. 12). The claim is stated, not shown, in the open text. It was published in October 2019, before Filecoin's Coinbase series starts, so the whole sample is after it.
- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source of the family's trend gates, and stays the main source here. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there, as for the units it revises.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It supports the market factor and coin momentum, not this rule.

## What the dependency graph says

FIL-USD is not a member of the dependency graph (build of 2026-12-08), and it has no ticker report in `docs/tickers/`. So the thesis uses no graph edges.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, and FIL-USD's close is above the mean of its last 50 daily closes, and `efficiency(price, 50)` of FIL-USD is above 0.28, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`, kept from the revised units, not tuned. `min_efficiency: 0.28`, which is set before the test from a random walk, not tuned. For a random walk with normal steps, the expected net change over n steps is about √n times the expected size of one step, so the expected ratio is about 1/√n. Over 50 steps that is 0.14. The threshold is twice it, 2/√50 = 0.28: the gate opens only for a path that is twice as efficient as a typical random walk's.
- Family: `fil-btc-trend-gate`. This is its third trial.
- Benchmark: buy and hold FIL-USD.

## The result expected, and what refutes it

Expected: a Sharpe ratio above FIL-USD's -0.10 and above `fil-btc-own-trend-gate`'s +0.08, with fewer days in the coin and fewer switches, so that costs take less than the revised unit's 80%. The drawdown should be clearly smaller than the coin's 99.8%.

Refuted if the rule's Sharpe ratio after costs isn't above both FIL-USD's and `fil-btc-own-trend-gate`'s, or if its largest drawdown isn't below 90%.
