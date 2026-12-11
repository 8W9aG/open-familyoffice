# Long-only time-series momentum in bond ETFs, on total return in excess of bills

Draw `draw-1211232253`: a revise draw for `time-series-momentum-long-nofut` (monthly, in bonds). It is a new trial in the `time-series-momentum` family, and every earlier member stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-nofut`

`time-series-momentum-long-nofut` holds each of nine ETFs and FX pairs long when its 252-bar price return is above zero, with inverse-volatility weights capped at 25%, and bills otherwise. Its benchmark is cash. It is rejected under decision rule version 6 (#1562): its deflated Sharpe ratio, taken on the excess over bills, is 0.875 against the level 0.95.

Two things in it bear on bonds:

1. **Its bond legs read price, not total return.** `time-series-momentum-bonds` showed the defect: a bond fund pays most of its return as coupons, so the price return of TLT or HYG is its total return less about its yield. A price signal asks whether the fund fell less than its coupons, not whether it earned more than cash. Moskowitz, Ooi and Pedersen's signal is the excess return over the financing rate. The long-only member never tested its bond legs with that signal.
2. **The long-only form was never tested in bonds alone.** `time-series-momentum-bonds` tested the excess-return signal in TLT, IEF, AGG and HYG, but long or short against 1/N. It was rejected: Sharpe +0.14 against 1/N's +0.45. The rule did earn in the 2022 bear market (+16.2% against buy and hold's −24.8%), but a 12-month signal is short at the start of fast bond rallies, and the short leg lost in 2008, 2011, 2014 and 2020. The long-only member's answer to a negative trend is bills, not a short. In a rally the long-or-bills book loses only the rally's return over bills, not twice that.

This revision joins the two: the long-only, bills-when-out rule of `time-series-momentum-long-nofut`, applied to bond ETFs alone, on the excess-return signal of `time-series-momentum-bonds`.

## The claim

In US bond ETFs, a fund whose 12-month total return beats bills earns more than bills in the next month. A book that holds each of TLT, IEF, AGG and HYG when its 12-month total return less bills is above zero, and bills otherwise, earns more than bills after costs and UK tax, with a smaller drawdown than buy and hold.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find time-series momentum in each of their 13 bond futures. Their explanation is under-reaction at first and over-reaction later. A cycle of rate rises lasts several years, and the market prices each step only as it comes, so a year of returns below cash tends to go on. The long-or-bills rule steps aside for those years, as in 2022, and holds duration and credit when they pay more than cash.

Huang, Li, Wang and Zhou (2020) find that most of the profit of time-series momentum is on the long side, where assets also earn their risk premia. A bond fund's term premium and credit premium are such premia. The rule keeps them while the trend is up, and pays no short-side loss in rallies.

Those who lose to the rule are holders who must keep duration through a bear market, such as funds with a fixed benchmark, and investors who buy bonds for their yield and hold them while rates rise.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. Its sample ends in December 2009, and it was published in 2012.
- Huang, D., Li, J., Wang, L. and Zhou, G. (2020). Time series momentum: Is it there? *Journal of Financial Economics* 135(3), 774–794. Reviewed in `docs/literature/time-series-momentum-is-it-there.md`.
- `time-series-momentum-long-nofut.md` and `time-series-momentum-bonds.md`, for what failed.

## What the dependency graph says

TLT, IEF, AGG and HYG have no research report in `docs/tickers/`, and `registry/graphs/suggested-edges.json` has no edge into any of them. The thesis uses no graph edge.

## The exact rule

- Tickers: TLT (20+ year Treasuries), IEF (7–10 year Treasuries), AGG (the aggregate index) and HYG (high-yield credit), from Yahoo Finance, as in `time-series-momentum-bonds`.
- Horizon: `monthly`. The rule acts at the start of each month.
- Parameters: `lookback: 252`, `vol_window: 63`, `percent: 100`, `zero: 0`, `max_weight: 0.25`.
- Excess return: the fund's total return over the last 252 bars, with dividends reinvested, less the mean of FRED's three-month bill rate (`DTB3`) over its last 252 values divided by 100. This is the signal of `time-series-momentum-bonds`.
- Score and condition: the excess return; a fund is held only when it is above `zero`.
- Sizing: `weights: inverse_volatility` over `vol_window` bars, `side: long`, `cap: max_weight`, as in `time-series-momentum-long-nofut`. With four funds, the 25% cap binds on each fund whenever three or more are held, so each fund is in effect a quarter of the book, in the fund or in bills.
- Benchmark: `cash` (`DTB3`), as in `time-series-momentum-long-nofut`.

## The result expected, and what refutes it

Expected: a positive mean excess over cash after costs and UK tax, costs under a third of the gross Sharpe ratio, a maximum drawdown under half of buy and hold's (TLT and IEF fell 39% together), and a net Sharpe ratio above `time-series-momentum-bonds`'s +0.14. The family now has 24 trials, and bonds' excess over bills is small, so a deflated Sharpe ratio of 0.95 on the excess over bills is unlikely. The expected verdict is `rejected` on that check, with the other checks passed.

Refuted if the mean excess over cash after costs and tax is at or below zero, or the net Sharpe ratio is at or below `time-series-momentum-bonds`'s +0.14. If the excess is positive only before Moskowitz, Ooi and Pedersen's sample end (2009-12-31) and not after it, the edge didn't hold out of sample.
