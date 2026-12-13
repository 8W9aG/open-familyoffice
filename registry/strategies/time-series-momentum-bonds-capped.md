# Capped long-only trend in bond funds, with a high-yield fund from 1980

Draw `draw-1213134042`: a revise draw for `time-series-momentum-long-capped` (monthly), in bonds, in the `time-series-momentum` family. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped`

- **It didn't run its own rule** (#1870). Its spec has `side: long` with no `when`, so its backtest held all six assets every month. `time-series-momentum-long-capped-trend` added the filter and was rejected too: Sharpe +0.54, drawdown 21%.
- **Its trend signal read price, not total return.** Its TLT leg left out the coupons, which are most of a bond fund's return. So a bond fund could show a negative 12-month price return while it earned more than bills.
- **Its mean excess over its benchmark was negative,** and its DSR (0.948) was under the level.

The family's bond trials then fixed the signal but tested only from 2003. `time-series-momentum-bonds-long-excess` (Sharpe +0.28) and `time-series-momentum-bonds-vote` (Sharpe +0.28) both held TLT, IEF, AGG and HYG, which list from 2002 and 2007. So their sample held one bond bear market, 2022. The `wanted` entry of `time-series-momentum-bonds-long-excess` asks for a sample with the earlier bear markets. Their 63-bar weights also moved a lot each month.

## The claim

The capped long-only trend rule of `time-series-momentum-long-capped`, run with its trend filter on bond funds' total return less bills, beats bills after costs and tax. This holds over a sample from 1981 that includes the rate rises of 1994 and 1999 and the credit crises of 1990, 2001 and 2008, not only 2022.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find time-series momentum in bond futures as in other asset classes. Their explanation is that investors under-react to news at first and over-react later. In bonds, central banks move rates in long cycles, and the market adjusts the yield curve slowly. In credit, defaults come in waves. So a bond fund whose total return has beaten bills for a year tends to keep doing so for a time. A long-only rule loses in a bond bear market only until its 12-month excess return turns negative. After that it holds bills. The cap of a third keeps one fund from holding the whole book when few trend up, as in `time-series-momentum-long-capped`. Those who lose to the rule are holders who keep bond funds whatever the trend, such as a fixed 60/40 book, in the first months of a bear market.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`. Sample end 2009-12-31, as the family's earlier specs give it. Published 2012.
- Huang, Li, Wang and Zhou (2020), reviewed in `docs/literature/time-series-momentum-is-it-there.md`, for dropping the shorts.
- `time-series-momentum-long-capped`, `time-series-momentum-long-capped-trend`, `time-series-momentum-bonds-long-excess` and `vwehx-200-day-trend`, whose VWEHX prices start in 1980.

## What the dependency graph says

TLT, IEF, AGG, HYG and VWEHX have no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into any of them. The thesis uses no graph edge.

## The exact rule

- Tickers: TLT, IEF, AGG, HYG and VWEHX. A fund enters the book when it has 252 bars. Before 2002, the book can hold only VWEHX.
- Signal: at the start of each month, a fund is held when its total return over the last 252 bars, with dividends reinvested, less the mean of the three-month bill rate (DTB3) over its last 252 values divided by 100, is above zero.
- Sizing: the held funds are weighted inverse to their volatility over the last 252 bars and scaled to a gross of 1. Each share is capped at a third (`third: 0.3333`), and the rest stays in bills.
- Parameters: `lookback: 252`, `vol_window: 252`, `third: 0.3333`, from `time-series-momentum-long-capped`. No other value is tried.
- `family: time-series-momentum`. Benchmark: cash (DTB3).

## The result expected, and what refutes it

Expected: a net Sharpe ratio of at least 0.40 from 1981, above the +0.28 of the bond trials from 2003, with a maximum drawdown no deeper than 15%.

Refuted if the net Sharpe ratio is below 0.40, or the drawdown is deeper than 15%, or the deflated Sharpe ratio, over the family's trials, is below the harness's level.
