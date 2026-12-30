# Filecoin while bitcoin is above its 50-day mean

Draw `draw-1209065328`: an explore draw for a daily strategy in the crypto market. The draw suggested FIL-USD, which no strategy trades yet. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin's trend reads the crypto market's, so gating an altcoin on it beats holding the altcoin.
- **Rule:** Each day, hold FIL-USD while BTC-USD closes above its 50-day mean, else bills.
- **Result:** Sharpe +0.04 against FIL-USD's -0.11 from 2021 to 2026, with a drawdown of 99% against 99.8%; rejected.

## The claim

Each day, hold FIL-USD while BTC-USD's close is above the mean of its last 50 daily closes. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, because it is out of the coin in most of the long crypto declines.

## The mechanism

An altcoin such as Filecoin moves mostly with the crypto market. Liu, Tsyvinski and Wu (2022) find that one market factor carries most of the variation of coin returns, and bitcoin is most of that market. So the market's trend decides most of an altcoin's path, and the altcoin's own idiosyncratic moves add noise to a trend read on its own price. Bitcoin's price is the cleanest reading of the market's trend: it is the deepest market, and the most watched.

A coin has no cash flows to value, so its holders learn its value slowly, from past prices. Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which this slow learning makes the ratio of the price to its moving average forecast returns, and find that it does for bitcoin. If the market's trend carries over to the coins that move with it, the altcoin's holders who hold through a market decline, or buy late into a rise, lose to the rule.

Altcoin declines are deeper than bitcoin's: Filecoin fell more than 95% from its 2021 high. A gate that is out of the coin for most of such a decline gives up much less than the coin.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there. It tests bitcoin's own trend, not a gate on another coin.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It supports the market factor, not the rule.
- The 50-day window is this thesis's own choice, not tuned. It is longer than the 20 days of `crypto-trend-ma`, whose costs took its edge, so it should switch less often.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`.
- Benchmark: buy and hold FIL-USD.

## The result expected, and what refutes it

Expected: a higher Sharpe ratio than buying and holding FIL-USD, and a much smaller drawdown. FIL-USD's own Sharpe ratio is likely below zero over its short history, so the rule's absolute Sharpe ratio may be low too.

Refuted if the rule's Sharpe ratio after costs isn't above FIL-USD's, or if its drawdown isn't clearly smaller.

## The result

`uv run python scripts/backtest.py fil-btc-trend-gate`, from 2021-01-29 to 2026-12-08 (2,140 daily bars), after Coinbase's costs and before UK tax. Verdict: **rejected**.

| | The rule | FIL-USD bought and held |
| --- | --- | --- |
| Return a year | -15.5% | -49.9% |
| Volatility a year | 84% | 113% |
| Sharpe ratio | +0.15 | -0.10 |
| Largest drawdown | -98.1% | -99.8% |

- It was in FIL-USD on 52% of days. Its mean excess over the benchmark is positive, so the "excess after costs and tax" check passed.
- It failed the deflated Sharpe ratio (DSR 0.65 against 0.95, over 1 trial) and StepM, which doesn't reject a zero alpha.
- Costs took 68% of its Sharpe ratio before costs, over Carver's limit of a third, though the 50-day window switched less often than the 20-day `crypto-trend-ma`.
- Its excess over BTC-USD, the market's competitor, is negative: holding bitcoin did better than this gate on Filecoin.
- **After the source.** The backtest is split at Detzel et al.'s publication (2021-12-31). Before it, 337 bars in Filecoin's first year, the rule's Sharpe ratio was +2.04 against the coin's +1.02. After it, over 1,803 bars, it was -0.36 against -0.38. So nearly all of the edge came from the year before the source, and the edge didn't hold after it.

**Did the thesis hold?** In part, and not enough. The Sharpe ratio is above the coin's, as expected. But the drawdown is not clearly smaller: the rule lost 98% of its value against the coin's 99.8%. Filecoin fell through many bitcoin rallies after 2021, so a gate on bitcoin's trend kept the book in a coin with its own long decline. The market factor didn't carry this coin's path, and the second test of the refutation is met.

## What it did without

- **One survivor.** Filecoin is one altcoin, picked because the draw suggested it. A test across many altcoins, with the dead ones, would say whether the gate works for the class or failed for this coin. That needs a survivor-free crypto dataset (#663).
- **A short sample with no crisis window.** Filecoin's Coinbase series starts in 2021, so the sample covers one crypto bear market, from 2021 to 2022, and none of the harness's crisis windows.
- **The paper.** Detzel et al. (2021) is paywalled (#1064), so its windows and sample end weren't read, and the split is at its publication.
- **Bad ticks.** The data check flagged moves over 4σ, the largest +59% on 2021-02-09, in the coin's first weeks. They are likely real moves in a new listing, and they fall in the year before the source.

## Literature issues opened

None. Detzel et al. (2021) is #1064, and Liu, Tsyvinski and Wu (2022) has a review in `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 78 of 2,147 days change by more than 0.02 points, and the largest change is 0.11 points. The Sharpe ratio goes from +0.031 to +0.037, the return a year goes from −23.7% to −23.3%, and the largest drawdown stays 98.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
