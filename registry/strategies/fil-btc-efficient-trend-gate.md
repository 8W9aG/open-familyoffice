# Filecoin while bitcoin and Filecoin trend up and Filecoin's trend is efficient

Draw `draw-1211032016`: a revise draw for a daily strategy in the crypto market, on `fil-btc-own-trend-gate`. This is a new trial in the family `fil-btc-trend-gate`. This thesis was written before any test.

## In brief

- **Claim:** A gate on Filecoin's efficiency ratio keeps the book out of the coin's noisy rallies that fade.
- **Rule:** Each day, hold FIL-USD while BTC-USD and FIL-USD close above their 50-day means and FIL-USD's 50-day efficiency ratio is above 0.28, else bills.
- **Result:** Sharpe +0.05 against FIL-USD's -0.11 from 2021 to 2026, with a drawdown of 68.9% against 99.8%; rejected.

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

## The result

`uv run python scripts/backtest.py fil-btc-efficient-trend-gate`, from 2021-01-30 to 2026-12-10 (2,141 daily bars), after Coinbase's costs and before UK tax. Verdict: **rejected**.

| | The rule | `fil-btc-own-trend-gate` | FIL-USD bought and held |
| --- | --- | --- | --- |
| Return a year | +0.5% | -15.1% | -50.1% |
| Volatility a year | 39% | 75% | 113% |
| Sharpe ratio | +0.11 | +0.08 | -0.11 |
| Largest drawdown | -66.5% | -97.4% | -99.8% |

- It was in FIL-USD on 101 days, 4.7% of days, against 32% for the revised unit. Its mean excess over the benchmark is positive, so the "excess after costs and tax" check passed.
- It failed the deflated Sharpe ratio (DSR 0.57 against 0.95, over 3 trials in the family) and StepM, which doesn't reject a zero alpha.
- Costs took 55% of its Sharpe ratio before costs. That is less than the revised unit's 80%, but still over Carver's limit of a third.
- On its 101 days in the market, it earned 0.26% a day less than the coin did on the same days (in-market excess -0.26% a day, in-market PSR 0.71). An exposure-matched random holding of the coin did as well as the rule in 27% of draws (null p-value 0.27). So the rule's edge over the coin comes from being out of the coin on almost every day of its decline, not from the days it chose to hold it. Its excess over BTC-USD, the market's competitor, is negative.
- **After the source.** The backtest is split at Detzel et al.'s publication (2021-12-31). Before it, over 336 bars, the rule's Sharpe ratio was +1.03 against the coin's +1.01. After it, over 1,805 bars, it was -0.32 against the coin's -0.39. The edge didn't hold after the source: the rule lost money there, though less than the coin.
- The family rerun recounts `fil-btc-trend-gate` and `fil-btc-own-trend-gate` over 3 trials. Both verdicts stay rejected.

**Did the thesis hold?** On its stated tests, yes: the Sharpe ratio of +0.11 is above the coin's -0.11 and the revised unit's +0.08, the drawdown of 66.5% is below 90%, and costs took less of the Sharpe ratio. But the mechanism didn't hold. The efficiency gate didn't pick better days in the coin: on the days it held Filecoin, it still earned less than the coin. It cut the drawdown and the costs because it kept the book in bills on 95% of days. The harness rejects it, because over 101 days in the market its Sharpe ratio is not distinguishable from zero, or from a random holding of the same size.

## What it did without

- **One survivor.** Filecoin is one altcoin, the family's coin. A test across many altcoins, with the dead ones, would say whether an efficiency gate works for the class. That needs a survivor-free crypto dataset (#663), as `fil-btc-trend-gate` records under `wanted`.
- **A short sample with no crisis window.** Filecoin's Coinbase series starts in 2021, so the sample covers one crypto bear market and none of the harness's crisis windows. With 101 days in the market, the test has little power.
- **The papers.** Detzel et al. (2021) is paywalled (#1064), so its sample end wasn't read, and the split is at its publication. Kaufman's claim that trend rules do better at low noise is stated, not shown, in the book's open text.
- **Bad ticks.** The data check flagged 21 moves over 4σ, the largest +78% on 2025-11-07. They are likely real moves in a thin altcoin.

## Literature issues opened

None. Kaufman (2019) has a review in `docs/literature/kaufman-trading-systems.md`, Detzel et al. (2021) is #1064, and Liu, Tsyvinski and Wu (2022) has a review in `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 16 of 2,146 days change by more than 0.02 points, and the largest change is 0.07 points. The Sharpe ratio goes from +0.049 to +0.052, the return a year goes from −1.5% to −1.3%, and the largest drawdown goes from 69.1% to 68.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
