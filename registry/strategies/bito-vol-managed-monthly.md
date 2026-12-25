# Monthly volatility-managed Bitcoin futures ETF (BITO)

## In brief

- **Claim:** Scaling BITO down when its volatility is high, but rebalancing only monthly, beats holding BITO after costs.
- **Rule:** At the start of each month, hold BITO at min(1.0, 0.30 / its 21-day annualized volatility), with the rest in bills.
- **Result:** Sharpe -0.04 against BITO's -0.04 from 2021 to 2026, with a drawdown of 58% against 74%; rejected.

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

## The result

The test: `uv run python scripts/backtest.py bito-vol-managed-monthly`, on Yahoo Finance daily `BITO` bars from 2021-12-02 to 2026-12-11 (1,262 trading days, about five years), acting at the start of each month. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs. The returns are before UK tax, with `BITO`'s monthly distributions net of the tax withheld at source. The benchmark is `BITO` bought and held. The family now has two trials, so `bito-vol-managed` was rerun with `--family` and its record is committed with this one.

**Verdict label: rejected.** The deflated Sharpe ratio was **0.407** against 0.95, over 2 trials, and StepM did not reject zero alpha at a family-wise error of 10%. The look-ahead oracle, the position check (63.8% mean gross exposure) and the excess after costs and tax passed: the mean excess over `BITO` was **+0.000023** a period. The trading-speed warning still failed, but only just: costs took **36%** of the Sharpe ratio before costs, against Carver's limit of 33%.

| Metric | Strategy, net | Buy and hold (`BITO`) |
| --- | --- | --- |
| Total | −16.1% | −47.4% |
| A year | −3.4% | −12.0% |
| Volatility | 35.3% | 54.0% |
| Sharpe ratio | −0.04 | −0.04 |
| Max drawdown | −58.5% | −73.6% |

Against the daily parent, on the rerun of the same data (`backtests/bito-vol-managed.json`):

| Metric | Monthly (this unit) | Daily (`bito-vol-managed`) |
| --- | --- | --- |
| Sharpe ratio, net | −0.04 | −0.22 |
| A year | −3.4% | −8.5% |
| Max drawdown | −58.5% | −53.3% |
| Turnover a day | 1.0% | 2.5% |
| Costs, sum over the run | 8.3% of capital | 17.2% of capital |
| Costs as a share of gross Sharpe | 36% | 791% |
| Mean excess over `BITO` a period | +0.000023 | −0.000284 |
| DSR (2 trials) | 0.407 | 0.261 |

**After the source.** All 1,262 periods are after Moreira and Muir's sample end (2015). In that span the harness's check found a Sharpe ratio of +0.08 against the benchmark's +0.03, with a mean excess of +0.004% a period, so the check passed. The check computes its Sharpe ratios in another way from the table above, so its numbers differ from the table's, but both show the book at or above `BITO`.

**The thesis did not hold, but the change did what it was meant to do.** The monthly rebalance cut the costs by half and the turnover by 60%. This took the net Sharpe ratio from −0.22 to −0.04 and the mean excess over `BITO` from negative to positive. The book kept most of the risk reduction: volatility of 35% against 54%, and a drawdown of 58% against 74%. Because the variance drag was smaller, the compound return was −16% against `BITO`'s −47%. But the net Sharpe ratio was only equal to `BITO`'s, and the DSR was far below 0.95. Two of the refutation conditions came true: the DSR failed, and the costs were still just above one third of gross Sharpe. As the parent's gross decomposition showed, volatility scaling on `BITO` cuts risk, but gives no gain in Sharpe ratio before costs on this sample. A slower rebalance can remove the cost drag, but it can't add a gain that isn't there. The drawdown was 5 points deeper than the daily rule's, because the monthly rule reacts to a volatility spike up to a month late.

The parent's rerun changed its numbers but not its verdict. Its write-up gives a net Sharpe ratio of −0.13 from an earlier run, and the rerun on the current data and costs gives −0.22. Both are rejected.

## What it did without

- **A quoted spread for `BITO`.** The registry has no `spread` for `BITO`, so each fill pays a spread estimated from the daily high-low range, which is wide for a Bitcoin fund. A spread from the issuer's quote would lower the 8.3% of costs and could take the trading-speed check under one third. It would not change the DSR much, because the gross Sharpe ratio is no better than `BITO`'s. This unattended run could not fetch the quote.
- **A total-return volatility in the sizing (#1251).** `target_volatility` reads `Close` changes, so `BITO`'s monthly ex-dividend drops make `σ_21` slightly too high.
- **A longer sample.** `BITO` started in October 2021, at a Bitcoin peak. Five years with no crisis window from the harness's list is too short for a DSR of 0.95 on a gain this small.
- **A spot Bitcoin ETF.** A spot fund pays no futures roll and makes no large monthly distributions. No spot Bitcoin ETF is registered.

## Literature issues opened

- None. Moreira and Muir (2017), Harvey et al. (2018) and Cederburg et al. (2020) are reviewed in `docs/literature/`, and Liu and Tsyvinski (2021) is tracked in #1158.
