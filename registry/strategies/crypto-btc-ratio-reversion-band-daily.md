# Altcoins stretched below bitcoin while bitcoin trends up

Draw `draw-1222221505`: a revise draw for a daily strategy in the crypto market. It drew `fil-btc-relative-trend-gate`, so this unit is a new trial in the family of `fil-btc-trend-gate`. This thesis was written before any test.

## In brief

- **Claim:** An altcoin stretched far below its 50-day price in bitcoin catches up while bitcoin trends up.
- **Rule:** Each day bitcoin is above its 50-day mean, hold each of 13 coins from a ratio z-score below -1 until it is back at 0, else bills.
- **Result:** Sharpe +0.23 against the 13 coins' buy and hold +0.70 from 2016 to 2026, with a drawdown of 59% against 94%; rejected.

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

## The result

`uv run python scripts/backtest.py crypto-btc-ratio-reversion-band-daily --family`, from 2016-07-08 to 2026-12-21 (3,819 daily bars), after Coinbase's costs and before UK tax. Verdict: **rejected**.

| | The rule | The 13 coins bought and held | 1/N |
| --- | --- | --- | --- |
| Return a year | +5.1% | +26.1% | +15.6% |
| Sharpe ratio | +0.23 | +0.70 | +0.60 |
| Largest drawdown | -59.3% | -93.8% | -95.3% |

The rule's volatility was 27% a year, against 88% for the coins bought and held.

- **It failed each check that decides the verdict, except the least position and the look-ahead oracle.** The deflated Sharpe ratio is 0.260 against 0.95, over the family's 5 trials. StepM doesn't reject a zero alpha. The excess check failed, with a monthly Sharpe ratio 0.12 below the benchmark's. The drawdown of 59.3% is over the cap of 50%.
- **Its days were no better than chance.** It held at least one coin on 49% of days, with 21% of the book in coins on average. A random holding of the same exposure did better in 74% of draws (null p-value 0.74).
- **The smaller drawdown is from holding less.** With a fifth of the book in coins, a fall in the coins costs the book less. The null test above says that the choice of days added nothing to that.
- **The band didn't fix the costs.** Costs took 71% of the Sharpe ratio before costs. The book still turned over 3.4% a day.
- **After the source.** The backtest is split at the end of Dobrynskaya's sample, 2020-12-31. Before it, over 1,638 bars, the rule's Sharpe ratio was +0.30 against the benchmark's +1.14. After it, over 2,181 bars, it was +0.33 against +0.34. The mean excess over the benchmark is negative on both sides, so there was no edge after the source.

**Did the thesis hold?** No. Both tests of the refutation are met: the Sharpe ratio isn't above that of the coins bought and held, and the null p-value is above 0.05.

**What it says about the unit it revises.** The guess in `fil-btc-relative-trend-gate`'s write-up doesn't carry over. Filecoin did better on the days when its ratio to bitcoin was low, but in 13 other coins, a low ratio didn't pick good days. So the Filecoin pattern is more likely to be that one coin's history than a rule about altcoins. This is not a clean copy of the Filecoin split: this unit uses a z-score and a band, not the ratio's side of its mean. Relative strength against bitcoin over 50 days has now failed in this family in both directions, on different coins.

**The family.** The rerun recounts the four earlier units over 5 trials, with data to 2026-12-21. All four stay rejected.

## What it did without

- **A universe chosen as of each day.** The 13 coins were chosen after the run's start, from coins listed by 2019. Delisted ones are in it, but coins that never reached Coinbase are not. That can favour both the rule and its benchmark. A survivor-free crypto dataset is #663.
- **Many coins in the early years.** The run starts with ETH-USD alone, and the others list later, so the first years test few coins.
- **Quoted spreads.** The spreads are estimated from each day's range, which matters for a rule whose costs took most of its Sharpe ratio. `wanted` in the spec records the dataset.
- **The paper.** Only the abstract of Dobrynskaya (2023) was read, so its exact sorts and horizons beyond a month weren't used.

## Literature issues opened

None. Dobrynskaya (2023) is #2655, Detzel et al. (2021) is #1064, and Liu, Tsyvinski and Wu (2022) has a review in `docs/literature/crypto-risk-factors.md`.
