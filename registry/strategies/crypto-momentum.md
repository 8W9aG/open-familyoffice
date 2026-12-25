# Crypto momentum on BTC and ETH

This unit predates write-ups, so its spec's description (`crypto-momentum.yaml`) states its claim and rule. This page records a change to its verdict.

## In brief

- **Claim:** A coin that rose over the last week keeps rising (Liu, Tsyvinski and Wu), so weekly momentum on two coins beats holding both.
- **Rule:** At the start of each ISO week, hold each of BTC-USD and ETH-USD in equal shares while its 7-day return is above zero, else bills.
- **Result:** Sharpe +0.05 against the benchmark's +1.06 from 2015 to 2026, with a drawdown of 98% against 88%; rejected.

## Its family's trials (2026-12-02, #1256)

Its revisions name this unit as their family (#1217), so its deflated Sharpe ratio now counts every trial of the family: 4, with `crypto-momentum-90d`, `crypto-momentum-180d` and `bitcoin-momentum-180d`. Its earlier record counted 1. The rule, its data and its Sharpe ratio are unchanged, so the trial count alone moves its DSR, from 0.974 to 0.873, under the level of 0.95. **Its verdict label changes from candidate to rejected.**

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-08-04, not 2014-09-30. The Sharpe ratio went from -0.01 to +0.09. The verdict doesn't change: rejected.

## Note, 2026-12-25: a purchase spends only the cash that the bar has

When the volume cap cut a sale, the purchase beside it still filled in full. So the run held more than its limit. Now the purchase waits for the sale (#4243). The rerun at the record's time also uses the units that remain after each cost (#4000). The Sharpe ratio goes from +0.03 to +0.05, and the largest drawdown goes from 98.0% to 97.9%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
