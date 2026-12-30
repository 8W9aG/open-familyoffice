# Filecoin while both bitcoin and Filecoin are above their 50-day means

Draw `draw-1210050716`: a revise draw for a daily strategy in the crypto market, on `fil-btc-trend-gate`. This is a new trial in that unit's family. This thesis was written before any test.

## In brief

- **Claim:** Gating Filecoin on its own trend as well as bitcoin's keeps the book out of the coin's own decline.
- **Rule:** Each day, hold FIL-USD while both BTC-USD and FIL-USD close above their 50-day means, else bills.
- **Result:** Sharpe -0.05 against FIL-USD's -0.11 from 2021 to 2026, with a drawdown of 98.5% against 99.8%; rejected.

## The claim

Each day, hold FIL-USD only while BTC-USD's close is above the mean of its last 50 daily closes and FIL-USD's own close is above the mean of its last 50 daily closes. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, and its drawdown is clearly smaller than the coin's and than `fil-btc-trend-gate`'s.

## What failed in the unit it revises

`fil-btc-trend-gate` held FIL-USD whenever bitcoin was above its 50-day mean. Its Sharpe ratio was +0.15 against the coin's -0.10, but its drawdown was 98% against the coin's 99.8%, and it was rejected. Its write-up found the cause: Filecoin fell through many bitcoin rallies after 2021, so the gate on bitcoin's trend kept the book in a coin with its own long decline. The market factor didn't carry this coin's path.

This revision adds a second condition that reads the coin's own trend. The book holds Filecoin only when the market and the coin both rise. In a bitcoin rally that Filecoin doesn't join, the coin's price stays below its own mean, and the book stays in bills.

## The mechanism

Liu, Tsyvinski and Wu (2022) find that one market factor carries most of the variation of coin returns, and that coins also show time-series momentum of their own. Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which holders of an asset with hard-to-value fundamentals learn its value slowly from past prices, so that the price over its moving average forecasts returns. Filecoin has no cash flows to value either, so the same slow learning applies to its own price, not only to bitcoin's.

The market gate keeps the book out in crypto-wide declines. The coin's own gate keeps the book out while the coin falls on its own news, such as token unlocks and the supply that miners sell. The holders who keep the coin through its own decline lose to the rule.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there, as for the revised unit.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It supports the market factor and coin momentum, not this rule.
- The 50-day window is kept from the revised unit, not tuned, so that the only change is the second condition.

## What the dependency graph says

FIL-USD is not a member of the dependency graph (build of 2026-12-08), and it has no ticker report in `docs/tickers/`. So the thesis uses no graph edges.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, and FIL-USD's close is above the mean of its last 50 daily closes, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`, for both means.
- Family: `fil-btc-trend-gate`.
- Benchmark: buy and hold FIL-USD.

## The result expected, and what refutes it

Expected: a Sharpe ratio above FIL-USD's and above `fil-btc-trend-gate`'s +0.15, and a drawdown clearly smaller than both, as the book is out of the coin for most of its own decline after 2021. The book holds the coin on fewer days, so its costs may still take much of its edge.

Refuted if the rule's Sharpe ratio after costs isn't above FIL-USD's, or if its largest drawdown isn't clearly smaller than the coin's 99.8%, for example not below 90%.

## The result

`uv run python scripts/backtest.py fil-btc-own-trend-gate`, from 2021-01-29 to 2026-12-09 (2,141 daily bars), after Coinbase's costs and before UK tax. Verdict: **rejected**.

| | The rule | `fil-btc-trend-gate` | FIL-USD bought and held |
| --- | --- | --- | --- |
| Return a year | -15.1% | -15.5% | -49.6% |
| Volatility a year | 75% | 84% | 113% |
| Sharpe ratio | +0.08 | +0.15 | -0.10 |
| Largest drawdown | -97.4% | -98.1% | -99.8% |

- It was in FIL-USD on 32% of days, against 52% for the revised unit. Its mean excess over the benchmark is positive, so the "excess after costs and tax" check passed.
- It failed the deflated Sharpe ratio (DSR 0.55 against 0.95, over 2 trials in the family) and StepM, which doesn't reject a zero alpha.
- Costs took 80% of its Sharpe ratio before costs, over Carver's limit of a third. The second condition made the book switch on the coin's own noise, so costs took more than the 68% of the revised unit.
- On its days in the market, it earned less a day than the coin did (in-market excess -0.16% a day). Its excess over BTC-USD, the market's competitor, is negative.
- **After the source.** The backtest is split at Detzel et al.'s publication (2021-12-31). Before it, over 337 bars, the rule's Sharpe ratio was +2.08 against the coin's +1.02. After it, over 1,804 bars, it was -0.54 against the coin's -0.38. The edge didn't hold after the source, and the rule did worse than the coin there.
- The family rerun recounts `fil-btc-trend-gate` over 2 trials. Its verdict stays rejected.

**Did the thesis hold?** No. The Sharpe ratio is above the coin's, but below the revised unit's +0.15, and the drawdown of 97.4% is not clearly smaller than the coin's 99.8%: the refutation's second test is met. The gate on the coin's own trend took the book out on more days, but on the days it held the coin, it earned less than the coin did on the same days. A likely cause, not tested here, is that Filecoin's rallies above its 50-day mean in its long decline faded soon after the gate opened, so a 50-day trend on this coin gave many false starts. The revision didn't fix what failed in `fil-btc-trend-gate`.

## What it did without

- **One survivor.** Filecoin is one altcoin, the revised unit's coin. A test across many altcoins, with the dead ones, would say whether a double gate works for the class. That needs a survivor-free crypto dataset (#663), as `fil-btc-trend-gate` records under `wanted`.
- **A short sample with no crisis window.** Filecoin's Coinbase series starts in 2021, so the sample covers one crypto bear market and none of the harness's crisis windows.
- **The paper.** Detzel et al. (2021) is paywalled (#1064), so its sample end wasn't read, and the split is at its publication.
- **Bad ticks.** The data check flagged 21 moves over 4σ, the largest +78% on 2025-11-07. They are likely real moves in a thin altcoin.

## Literature issues opened

None. Detzel et al. (2021) is #1064, and Liu, Tsyvinski and Wu (2022) has a review in `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 81 of 2,147 days change by more than 0.02 points, and the largest change is 0.16 points. The Sharpe ratio goes from −0.060 to −0.053, the return a year goes from −24.1% to −23.6%, and the largest drawdown goes from 98.6% to 98.5%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
