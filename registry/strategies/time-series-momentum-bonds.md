# Time-series momentum in bond ETFs, on total return in excess of bills

Draw `draw-1204001427`: a revise draw for `time-series-momentum-etf` (monthly, in bonds). It is a new trial in the `time-series-momentum` family, and every earlier member stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-etf`

`time-series-momentum-etf` holds SPY, TLT, GLD, USO, EURUSD and BTC-USD long or short on the sign of each one's 252-bar price return, with inverse-volatility weights. It is rejected: Sharpe +0.29 against 1/N's +0.47, and costs took 35% of its Sharpe ratio.

Its only bond leg, TLT, has a defect of its own. The signal reads TLT's **price**, which leaves out the coupons. A bond fund pays most of its return as coupons, so its price return is its total return less about its yield. The signal thus asks whether TLT fell less than its coupons, not whether it earned more than cash. Moskowitz, Ooi and Pedersen's signal is the **excess return**: a futures return, which is already in excess of the financing rate. So the family's bond leg was never tested with the signal that the source uses. The other members leave this defect in place: `time-series-momentum-long-nofut` holds TLT and HYG on price too, and the futures members hold ZN and ZB, whose continuous series have roll jumps (#464).

## The claim

In US bond ETFs alone, the 12-month total return in excess of bills predicts the next month's excess return, with the same sign. A book long or short in each of TLT, IEF, AGG and HYG on that sign earns more than 1/N of the four, after costs.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find time-series momentum in each of their 13 bond futures, with t-statistics among the highest of the asset classes. Their explanation is under-reaction at first and over-reaction later. For bonds, a cycle of rate cuts or rate rises lasts several years, and the market prices each step only as it comes. So a year of returns above cash tends to go on. Hedgers who must hold duration, and investors who buy bonds for their yield, are on the other side.

## The sources

- Moskowitz, Ooi and Pedersen (2012), "Time series momentum", reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in December 2009, and it was published in 2012.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, which finds that much of the pooled evidence is a cross-sectional effect of mean returns.
- `time-series-momentum-etf.md`, for what failed.

## The exact rule

- Tickers: TLT (long Treasuries), IEF (7–10 year Treasuries), AGG (the aggregate index) and HYG (high-yield credit).
- Each month, the score of each ticker is its total return over the last 252 bars, with dividends reinvested, less the mean of FRED's three-month bill rate (DTB3) over its last 252 values, divided by 100. That mean is the bill rate's average over about the same year, a proxy for what bills earned in it.
- Side: `sign`. Long if the score is above 0, and short if below.
- Weights: inverse to each ticker's volatility of daily total returns over 63 bars, as in `time-series-momentum-etf`. Gross 1.
- Benchmark: the default, 1/N of the four.

Costs: TLT has a quoted spread of 1 bp, and HYG 1 bp from 2024. IEF and AGG have no `spread` in the registry, so the harness estimates theirs from daily ranges. iShares quotes a 30-day median of 0.01% for each, on 2026-12-02. To add it here would make the records of the 10 other strategies that hold IEF or AGG stale, so this test uses the estimate.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1/N's, a positive mean excess over 1/N, and costs under a third of the Sharpe ratio.

Refuted if the net Sharpe ratio is at or below 1/N's, or the mean excess over 1/N isn't above 0. The bond bull market to 2020 favours 1/N, which is long all the time. So the short leg must earn in 2022, the one long bear market in the sample, for the book to beat it.
