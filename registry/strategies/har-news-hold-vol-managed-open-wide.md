# Volatility-managed S&P 100 at the open, open-to-open forecast, overnight news and a wide buffer

A revision of `har-news-hold-vol-managed-open` (draw-1213084039), and the fifth trial in the family `har-vol-managed-open`. The thesis below was committed before any backtest of this strategy ran.

## In brief

- **Claim:** A 50% trading buffer cuts the fills of the news-sized S&P 100 book and raises its net Sharpe ratio above 0.473.
- **Rule:** At each open, hold each S&P 100 member at 1.5/N times min(1, 0.000112 over its forecast variance), and keep a position while its target is within 50% of it.
- **Result:** Sharpe +0.80 against SPY's +0.95 from 2024 to 2026, with a drawdown of 12% against 20%; rejected.

## The claim

`har-news-hold-vol-managed-open` lost its gain to commissions, not to its forecast. A buffer that keeps a position until its target moves by 50% of it, in place of 25%, removes most of the small fills. So the net Sharpe ratio rises above the old strategy's 0.473.

## What failed in the revised unit

The paper *Does Forecasting the Whole Holding Period Rescue the News Count?* (`papers/news-volatility-open-to-open/`) found these facts about `har-news-hold-vol-managed-open`:

- Before costs, its Sharpe ratio was 0.948, about that of SPY (0.941). After costs it was 0.473.
- The costs were 16.6% of the starting capital over three years. The turnover was 6.54% a rebalance, in 16,789 fills.
- The mean fill was about USD 340, so the minimum commission of USD 1 was about 29 bp of a fill. The commissions took nearly all the gain of the news count. The quoted spread took little.

A fill that changes a weight by a small amount pays the same USD 1 as a large fill. So the cost of this book comes from the number of fills more than from the turnover.

## The mechanism

The target weight of a stock moves each day with its forecast variance, but most of these moves are small and short. Gârleanu and Pedersen (2009, `docs/literature/dynamic-trading-transaction-costs.md`) show that an investor who pays to trade should trade part of the way to the target, and give less weight to a signal that decays fast. Carver (2015, `docs/literature/systematic-trading-carver.md`) uses a no-trade buffer round each position for the same reason. A wider buffer skips the small changes and keeps the large ones, such as a jump in forecast variance before earnings. The investor gives up a small part of the risk control and saves the broker's minimum fee on each skipped fill. The loser is the broker's revenue, not another trader: this is a cost saving, not a new edge.

## The sources

- Gârleanu and Pedersen (2009), *Dynamic trading with predictable returns and transaction costs* (`docs/literature/dynamic-trading-transaction-costs.md`).
- Carver (2015), *Systematic Trading* (`docs/literature/systematic-trading-carver.md`).
- Moreira and Muir (2017), *Volatility-managed portfolios* (`docs/literature/volatility-managed-portfolios.md`).
- Corsi (2009), the HAR model (`docs/literature/corsi-har-rv.md`).
- The project's paper on the open-to-open target (`papers/news-volatility-open-to-open/`), which gives the cost diagnosis above.

No source gives a sample end for a buffer of 50%, so the spec sets no `source` dates.

## What the dependency graph says

The rule uses no edges from the dependency graph. It sizes positions by each stock's own forecast variance and its own news count, and it does not predict returns from other series.

## The exact rule

Everything is as in `har-news-hold-vol-managed-open`, except the buffer:

- **Universe:** the same 132 current and former S&P 100 stocks with GDELT news since 2023. A stock must be a member on the day.
- **Timing:** It decides at 09:30 New York time and fills at that day's open (`fill: open`).
- **Forecast:** one regression over all the tickers of `log_hold` on the log range variance of the last day, its 5-day mean, its 22-day mean and the abnormal overnight news count, refit every 21 days from 2023-01-03, after 250 days.
- **Sizing:** each stock's share is 1.5/N times min(1, 0.000112 over its forecast variance), so the gross is at most 1.5.
- **Buffer:** a position is kept while its target is within **50%** of it (was 25%).
- **Benchmark:** `SPY`.
- **Family:** `har-vol-managed-open`, with 5 trials.

## The result expected, and what refutes it

Expected: fewer fills and lower costs than `har-news-hold-vol-managed-open`, and a net Sharpe ratio above its 0.473. The before-cost return will stay below SPY's, so the verdict will almost surely stay rejected: the buffer does not address the low gross exposure.

Refuted if the net Sharpe ratio is not above 0.473, or if the costs do not fall.

## The result

**Note, 2026-12-26 (#4316): rerun with better news counts for five companies, still rejected.** The `gdelt` series of BAC, TMUS, CTSH, BKNG and SLB now have the names that GDELT gives these companies, from 2023 on. Before, they missed almost all of the articles (`docs/analyses/gdelt-company-names.md`). On the 746 days that both records share, the net return a year is +12.80%, against +12.72% before. The test now ends on 2026-12-24. Over the whole test, the return a year is +13.0% and the Sharpe ratio is +0.80, against +17.3% and +0.95 for buy-and-hold. The DSR is 0.844 over 5 trials. The numbers below are from the earlier runs.

**Note, 2026-12-23 (#3811): rerun with page titles counted for six brands, still rejected.** The `gdelt` series of AMZN, AAPL, TSLA, UBER, NKE and CSCO now count an article when its page title names the brand, from 2023 on. Before, they missed most of those articles (`docs/analyses/gdelt-title-match.md`). On the 741 days that both records share, the net return a year is +12.14%, against +12.18% before. The test now ends on 2026-12-22. Over the whole test, the return a year is +12.7% and the Sharpe ratio is +0.78, against +16.9% and +0.93 for buy-and-hold. The DSR is 0.835 over 5 trials. The numbers below are from the earlier runs.

The test has 739 daily periods, from 2024-01-03 to 2026-12-11, with IBKR costs, quoted spreads from 2013, margin interest and UK tax. The family was rerun in one call at 2026-12-13, so the five strategies read the same bars. Each earlier member stays rejected.

**Verdict: rejected.** It fails the deflated Sharpe ratio (DSR 0.827 against 0.95, over 5 trials), StepM on alpha, and the excess over SPY after costs and tax (−0.019% a day).

| Metric | Strategy (net) | Old buffer (net) | SPY |
| --- | --- | --- | --- |
| Return a year | +12.45% | +7.91% | +15.56% |
| Volatility | 10.81% | 10.01% | 16.05% |
| Sharpe ratio | 0.764 | 0.388 | 0.853 |
| Sortino ratio | 1.053 | 0.534 | 1.216 |
| Maximum drawdown | −11.99% | −11.48% | −19.80% |
| Costs (share of starting capital) | 3.5% | 16.5% | |
| Turnover a rebalance | 2.04% | 6.44% | |
| Mean gross exposure | 96.1% | 91.5% | |

The old-buffer column is the rerun of `har-news-hold-vol-managed-open` on the same bars. On those bars its Sharpe ratio is 0.388, not the 0.473 of its first record, so the fair comparison is with 0.388.

**Did the thesis hold?** Yes, for its claim. The buffer cut the turnover by more than two thirds and the costs from 16.5% to 3.5% of the starting capital. The net Sharpe ratio rose from 0.388 to 0.764. The daily net return is higher by 1.67 bp (Newey-West t = 6.8, 6 lags), and the two books' returns have a correlation of 0.995. The gain is the saved commissions, as the mechanism said. It is a cost saving, not a new edge.

As expected, the book still earns less than SPY, and the verdict stays rejected. Its beta to SPY is 0.50, and its mean gross exposure is 96%, so it holds less market risk than SPY and earns less. The excess over an exposure-matched buy and hold is also negative (−0.023% a day).

There is no `source` date, so there is no after-the-source check.

## What it did without

- **Current quoted spreads.** The harness uses one quoted spread from 2013 for each stock (#2302).
- **Some members.** On the first day, it has 93 S&P 100 members. Most of the others had no full news history.
- **Delisted stocks.** The universe has only stocks that still trade.
- **A crisis.** The period has none of the harness's crisis windows.
- **A search over the buffer.** Only 50% was tried. Other widths would be more trials in this family.

## Literature

Every source is already reviewed in `docs/literature/`, so no literature issue was opened.
