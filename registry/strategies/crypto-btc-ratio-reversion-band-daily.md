# Altcoins stretched below bitcoin while bitcoin trends up

Draw `draw-1222221505`: a revise draw for a daily strategy in the crypto market. It drew `fil-btc-relative-trend-gate`, so this unit is a new trial in the family of `fil-btc-trend-gate`. This thesis was written before any test.

## The claim

When bitcoin trends up and an altcoin's price in bitcoin is stretched far below its 50-day mean, the altcoin catches up. So a rule that holds each of 13 Coinbase altcoins from such a stretch until its return to the mean earns more for its risk, after costs, than the 13 coins held all the time.

## What failed in the unit it revises

`fil-btc-relative-trend-gate` held FIL-USD while bitcoin was above its 50-day mean and the FIL/BTC ratio was above its own. Its Sharpe ratio was -0.61 against the coin's -0.10. A random holding of the same size did better in 98% of draws. Two things failed:

- **The sign.** Its write-up guessed, and did not test, that the coin's relative strength over 50 days reverted instead of continuing.
- **The churn.** It made 55 separate holdings, most of a few days, because a ratio close to its mean crosses it often. Its return before costs was not positive, and costs took more.

This revision tests that guess, and answers the churn with a band: a holding opens at one line and closes at another.

**Filecoin is left out on purpose.** The guess came from Filecoin's own test. In addition, the family's records almost give the answer there. The root holds Filecoin on every day that bitcoin trends up, and lost 15.4% a year. The drawn unit holds it on the part of those days when the ratio is above its mean, and lost 40.9% a year. So the other part must have gained, by about 43% a year before the difference in costs (0.846 / 0.591 - 1). A test on Filecoin would repeat that sum and not test the guess. The 13 coins here were not in any of the family's four trials.

## The mechanism

Dobrynskaya (2023) finds that momentum across coins lasts two to four weeks and reverses beyond a month, and that the past losers drive the reversal. A likely reason is overreaction: retail holders sell a coin that lags in a rally to chase the ones that lead, and push it too low. The rule buys from them. Those holders lose to it when the coin returns to its usual price in bitcoin. The 50-day window is beyond her month. The gate on bitcoin's trend keeps the book out of the market's long falls, when a low ratio is more likely to be a coin that is dying.

**Evidence against it, known before the test.** `crypto-btc-leads-laggards-weekly` bought the same 13 coins after a week in which they lagged a rising bitcoin, and its Sharpe ratio was -0.44. That is one week, inside the span in which Dobrynskaya finds momentum, so it does not settle 50 days. `crypto-reversal-quarterly` bought the four biggest losers of a quarter and did about as well as 1/N, not better. The [Tezos report](../../docs/tickers/XTZ-USD.md) (data_through 2026-12-16) says that XTZ-USD lost most of its value against bitcoin over its life. A coin that falls against bitcoin for years has a low ratio often, and a return to a falling mean pays little.

## The sources

- **Main source:** Dobrynskaya, V. (2023). Cryptocurrency momentum and reversal. *The Journal of Alternative Investments* 26(1), 65–76 (doi:10.3905/jai.2023.1.189). Only its abstract was read, for `crypto-reversal-quarterly`. It states a sample of 2014 to 2020, so the backtest is split at the end of 2020. The dates are the ones that unit records. The paper ranks coins by their own returns. It does not test a ratio to bitcoin, a z-score or a gate on bitcoin's trend: those are this unit's own.
- Detzel, Liu, Strauss, Zhou and Zhu (2021), *Financial Management* 50(1), 107–137 (#1064), is the source of the family's 50-day gate on bitcoin.
- Liu, Tsyvinski and Wu (2022), *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)), find three-week momentum, which is the opposite sign at a shorter horizon.

## What the dependency graph says

Of the coins here, only ETH-USD and the gate's BTC-USD are members of the dependency graph (build of 2026-12-15). Neither has a ticker report. The Tezos report gives no edges for its coin. So the thesis uses no graph edges.

## The exact rule

- Tickers traded: the 13 coins of the `crypto-coinbase` basket other than bitcoin, delisted ones too. They are ETH, LTC, BCH, ETC, ZRX, XLM, EOS, REP, LINK, XTZ, ALGO, DASH and OXT, each against the US dollar on Coinbase Exchange. Ticker read, not traded: BTC-USD.
- For each coin, each day: take the z-score of its close divided by bitcoin's close, over the last 50 values.
- A holding opens when that z-score is below -1. It closes when the z-score is at or above 0, or 50 days after the last day below -1.
- The coin is held only while BTC-USD's close is also above the mean of its last 50 closes.
- Each held coin takes a fixed slot of 1/13 of the book, and the rest is in bills. So one coin's trade never resizes another's, and a dying coin can't take the whole book.
- Parameters: `window: 50`, kept from the family. `open: 1`, `close: 0` and `hold: 50` are round numbers, chosen once. No other value is tried.
- Family: `fil-btc-trend-gate`. This is its fifth trial.
- Benchmark: buy and hold of the 13 coins, and 1/N.

## The result expected, and what refutes it

Expected: a small edge at best. The evidence above is mixed, and Coinbase's fees are high.

Refuted if either is true:

- The Sharpe ratio after costs isn't above that of the 13 coins bought and held.
- On its days in the market, the rule does no better than a random holding of the same size (null p-value above 0.05). Then the stretch picks no better days than chance, and any gain is only from holding less.

If both pass, the edge must also hold after 2020, the end of Dobrynskaya's sample.
