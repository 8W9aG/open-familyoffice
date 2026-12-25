# Bitcoin against ether by their three-week return with an entry band, hourly

Draw `draw-1225215355`: a revise draw for an hourly strategy in the crypto market, on `eth-btc-ratio-hourly`. This is a new trial in that family, not a replacement. Both earlier trials stay published, and the deflated Sharpe ratio counts all three. I wrote this thesis before any test.

## What failed in the family

- **`eth-btc-ratio-hourly` (trial 1):** faded stretches of more than two standard deviations in the 672-hour bitcoin-to-ether ratio. It lost before costs and ended rejected (net Sharpe −8.14, max drawdown −100% over 2016 to 2026).
- **`eth-btc-momentum-hourly` (trial 2):** reversed the sign to follow Liu, Tsyvinski and Wu's three-week (504-hour) crypto momentum on `BTC-USD` and `ETH-USD`. It ranked the two coins each hour with no buffer and held the leader long and the laggard short. On 2024 to 2026 hourly closes it earned a positive gross return, but zero-line chatter flipped the pair about 150 times a year. Coinbase Advanced US's 0.9% Intro taker fee plus range-estimated spreads wiped out the book. It ended with net Sharpe −6.37 and max drawdown −100% over 2016 to 2026.

Trial 2's write-up noted that holding the ranking until the return gap passes a band would cut flips. This trial tests that change.

## The claim

Adding a hysteresis band to the three-week relative return gap between `BTC-USD` and `ETH-USD` cuts zero-line chatter. That cut lets the relative trend survive Coinbase's taker fee and range-estimated spread. The pair opens only when one coin leads the other by more than 10 percentage points over 504 hours. It holds until that lead vanishes or goes stale. So the book trades far less often than `eth-btc-momentum-hourly`. It earns a positive net return after costs, with low exposure to the crypto market's direction.

## The mechanism

- **Why relative crypto momentum earns:** Liu, Tsyvinski and Wu (2022) document a three-week momentum factor in large cryptocurrencies. News specific to one network, such as protocol upgrades, ETF flows, or shifts in developer and institutional demand, reaches prices over weeks rather than hours.
- **Why a no-trade band improves net returns:** Gârleanu and Pedersen (2013) show that under proportional trading costs, optimal trading slows down relative to signal changes. With a fixed percentage fee per dollar traded, the optimal policy uses a no-trade band. Enter only when the expected edge exceeds the round-trip cost, and hold until the signal crosses back.
- **Who loses:** Traders who fade relative moves between bitcoin and ether on mean-reversion expectations lose, as in trial 1. High-turnover trend followers who flip positions on every hourly crossing of zero also lose, as in trial 2.

## The sources

- **Liu, Y., Tsyvinski, A. and Wu, X. (2022).** "Common risk factors in cryptocurrency", *Journal of Finance* 77(2), 1133–1177, reviewed in `docs/literature/crypto-risk-factors.md` from NBER working paper w25882 (May 2019). Its sample runs from 2014 to 2018 with no exact last day stated, so `sample_end` is `2018` and `published` is `2019`.
- **Gârleanu, N. and Pedersen, L. H. (2013).** "Dynamic trading with predictable returns and transaction costs", *Journal of Finance* 68(6), 2309–2340, reviewed in `docs/literature/dynamic-trading-transaction-costs.md`.
- **Gatev, E., Goetzmann, W. N. and Rouwenhorst, K. G. (2006).** "Pairs trading: performance of a relative-value arbitrage rule", *Review of Financial Studies* 19(3), 797–827, reviewed in `docs/literature/pairs-trading.md` (the parent's source).
- **The family's earlier trials:** `registry/strategies/eth-btc-ratio-hourly.md` and `registry/strategies/eth-btc-momentum-hourly.md`. Choosing a band after seeing trial 2's turnover loss carries hindsight, so this unit counts as trial 3 in `family: eth-btc-ratio-hourly`.

## What the dependency graph says

Neither `BTC-USD` nor `ETH-USD` has a research report in `docs/tickers/`, so no section 4 lists predictive edges for them. `registry/graphs/all.json` includes `yahoo-finance/BTC-USD` and `yahoo-finance/ETH-USD` as members, but this rule reads only the two coins' own hourly prices from Coinbase Exchange. It uses no dependency-graph edge and neither agrees nor disagrees with one.

## The exact rule

- **Tickers:** `BTC-USD` and `ETH-USD`, hourly bars from `coinbase-exchange`, with `coinbase-advanced-us` fees and range-estimated spreads (#1175).
- **Relative return spread:** each hour, compute each coin's 504-hour return minus the other coin's 504-hour return:
  `difference(difference(return(price, lookback), return(ticker(ETH-USD), lookback)), difference(return(ticker(BTC-USD), lookback), return(price, lookback)))`.
  For `BTC-USD` this equals `return(BTC-USD, 504) − return(ETH-USD, 504)`. For `ETH-USD` it equals the exact negative.
- **Hysteresis band:** `band(spread, open, close, hold)` with `lookback: 504`, `open: 0.10`, `close: 0`, and `hold: 504`.
  - `open: 0.10` requires a 10 percentage point three-week lead before opening the pair. That is about five times the ~2% round-trip fee and spread of flipping both legs on Coinbase Advanced US Intro.
  - `close: 0` holds the pair until the 504-hour return gap returns to zero or changes sign.
  - `hold: 504` matches the signal's three-week window and closes a stale trade if no hour in the last 504 exceeded the 10 percentage point gap.
- **Sizing:** `weights: equal`, `side: sign`. When the band outputs `+1` on one coin and `−1` on the other, hold the leader 50% long and the laggard 50% short. When the band outputs `0` on both, hold three-month US Treasury bills (`DTB3`).
- **Benchmark:** buy and hold of `BTC-USD` and `ETH-USD` (1/N at listing).
- **Parameters:** `lookback: 504`, `open: 0.10`, `close: 0`, `hold: 504`. I chose none of these on the data.

## The result expected, and what refutes it

**Expected:** turnover falls sharply relative to `eth-btc-momentum-hourly`, and costs stay below one third of gross Sharpe. The net return and Sharpe ratio are positive over both the full sample and the post-2018 out-of-sample window.

**Refuted if any of these holds:**

- The net Sharpe ratio over the full sample or after 2018 is at or below zero.
- Costs still destroy the gross edge (the trading-speed check fails).
- The deflated Sharpe ratio over 3 trials falls below the harness threshold of 0.95, or StepM fails.
