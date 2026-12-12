# Monthly volatility-managed Bitcoin futures ETF (BITO)

## The claim

At the start of each month, hold `BITO` (ProShares Bitcoin Strategy ETF, regulated NYSE Arca) at the weight `min(1.0, 0.30 / σ_21)`, where `σ_21` is the annualized volatility of `BITO`'s last 21 daily price changes. Keep the rest in three-month US Treasury bills (`DTB3`). This rule beats `BITO` bought and held on net Sharpe ratio after costs and UK tax.

This is a revision of `bito-vol-managed`, a new trial in its family. That unit used the same weight, but it rebalanced each day.

## What failed in bito-vol-managed, and what this revision changes

`bito-vol-managed` was rejected. Its book had a net Sharpe ratio of −0.01 against `BITO`'s +0.07 over 2021 to 2026, and a DSR of 0.491. Its costs took 110% of its gross Sharpe ratio. It turned over 2.4% of capital each day, about 600% a year, and `BITO` has no quoted spread in the registry, so each trade paid a spread estimated from the daily range. Before costs, its Sharpe ratio was +0.17 to +0.19, against +0.19 for `BITO`. So the volatility scaling cut the drawdown from 78% to 53%, but it added no gross Sharpe ratio, and the daily trades used up what was left.

This revision changes one thing: the rule acts once each month, not each day. The window, the target and the ticker stay the same, so the test isolates the rebalance frequency. Moreira and Muir (2017) rebalance their volatility-managed portfolios monthly, and `volatility-managed-spy` does the same. A monthly rebalance trades about 12 times a year, not about 250 times, so the costs should fall to a small fraction of the daily rule's.

## The mechanism

- **Volatility clusters, expected return does not follow it.** Bitcoin's realized volatility persists over weeks (Liu and Tsyvinski 2021). A book that holds less in volatile spells takes less of the crash risk, and gives up less of the mean return than of the variance (Moreira and Muir 2017; Harvey et al. 2018).
- **A month is slow enough to keep the costs small, and fast enough to follow a crypto regime.** The daily rule moved its weight a little each day, and most of those small trades only followed noise in `σ_21`. A monthly rule trades once, at the weight that the last month's volatility gives.
- **Who loses to it:** holders of `BITO` at full weight through its 70%-plus drawdowns, who pay a variance drag of about 14% a year (from the parent's write-up).

The cost of the change: the book reacts to a volatility spike up to a month late. In the parent's data, the worst days came in the high-volatility tercile, so some of the drawdown saving may be lost.

## The sources

- Moreira, A. and Muir, T. (2017). Volatility-managed portfolios. *Journal of Finance* 72(4), 1611–1644. Reviewed in `docs/literature/volatility-managed-portfolios.md`. This is the main source. The spec gives a sample end of 2015 and a publication year of 2017, the same as the parent's spec. The whole of `BITO`'s history (from 2021) is after the source.
- Harvey, C. R., Hoyle, E., Korgaonkar, R., Rattray, S., Sargaison, M. and Van Hemert, O. (2018). The impact of volatility targeting. *Journal of Portfolio Management* 45(1), 14–33. Reviewed in `docs/literature/impact-of-volatility-targeting.md`.
- Cederburg, S., O'Doherty, M. S., Wang, F. and Yan, X. (2020). On the performance of volatility-managed portfolios. *Journal of Financial Economics* 138(1), 95–117. Reviewed in `docs/literature/volatility-managed-portfolios-reply.md`. It finds that the out-of-sample gain of volatility scaling is often small.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *Review of Financial Studies* 34(6), 2689–2727 (literature issue #1158).

## What the dependency graph says

`BITO` has no ticker research report in `docs/tickers/`, so there is no section 4 to read. The rule reads only `BITO`'s own prices, so it uses no edge from the dependency graph.

## The exact rule

- Ticker: `BITO`, daily bars from Yahoo Finance.
- Horizon: `monthly`. The rule acts once, at the start of each month.
- Parameters: `window: 21`, `target_vol: 0.30`. These are the parent's values, fixed before its test. They were not tuned.
- Score: `price` with `dividends: reinvested`. With `side: long` and `weights: equal`, the rule holds `BITO` at all times, and only the sizing changes the weight.
- Sizing: `weights: equal`, `side: long`, `window: window`, `target_volatility: target_vol`. The interpreter scales the book down to a 30% annual volatility on the last 21 daily bars, and never up. The rest earns the bill rate.
- Family: `bito-vol-managed`.
- Benchmark: the default, `BITO` bought and held.

## The result expected, and what refutes it

Expected: turnover and costs fall by a large factor against the daily rule, so that the costs are inside Carver's limit of one third of gross Sharpe (`trading speed` passes). The realized volatility stays near 30% to 35%, and the drawdown stays well below `BITO`'s 78%. The parent's gross decomposition gave the scaling no gross Sharpe gain, so I expect the net Sharpe ratio to be near `BITO`'s, and the DSR to fail 0.95 on five years of data with two trials in the family. The most likely verdict is rejected.

Refuted if the net Sharpe ratio is at or below `BITO`'s, if the mean excess return over `BITO` after costs and UK tax is at or below zero, if the DSR is below 0.95, or if costs are still above one third of gross Sharpe.
