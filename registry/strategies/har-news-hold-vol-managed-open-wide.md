# Volatility-managed S&P 100 at the open, open-to-open forecast, overnight news and a wide buffer

A revision of `har-news-hold-vol-managed-open` (draw-1213084039), and the fifth trial in the family `har-vol-managed-open`. The thesis below was committed before any backtest of this strategy ran.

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
