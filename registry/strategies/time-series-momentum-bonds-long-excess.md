# Long-only time-series momentum in bond ETFs, on total return in excess of bills

Draw `draw-1211232253`: a revise draw for `time-series-momentum-long-nofut` (monthly, in bonds). It is a new trial in the `time-series-momentum` family, and every earlier member stays published unchanged. This thesis was written before any test.

## In brief

- **Claim:** A bond ETF whose 12-month total return beats bills earns more than bills the next month.
- **Rule:** Each month, hold each of TLT, IEF, AGG and HYG while its 12-month total return beats bills, at most a quarter each, else bills.
- **Result:** Sharpe +0.27 and +2.8% a year, against bills' +1.8% a year, from 2003 to 2026, with a drawdown of 9%; rejected.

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

## The result

The test: `scripts/backtest.py time-series-momentum-bonds-long-excess`, on Yahoo's prices from 2003-08-04 to 2026-12-10 (5,877 periods), rebalanced monthly. Idle cash earns FRED's three-month bill rate (`DTB3`), fills pay IBKR's US stock costs, and the result is before UK tax. The rule could start only when TLT and IEF had 252 bars; AGG and HYG join when they have theirs.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.200 against the level 0.95, over the family's 25 trials. StepM doesn't reject a zero alpha. The mean excess over cash after costs and tax is +0.000028 a period, so that check passed. The pool-candidate check failed: the in-market PSR is 0.909 against 0.95, and the exposure null's p-value is 0.371.

| Metric | This revision, net | Cash (`DTB3`) | `time-series-momentum-bonds` (long or short) | `time-series-momentum-long-nofut` |
| --- | --- | --- | --- | --- |
| A year | +2.8% | +1.8% | +2.5% | +6.2% |
| Volatility | 3.6% | 0.2% | 5.6% | 7.8% |
| Sharpe ratio | +0.28 | | +0.14 | +0.49 |
| Max drawdown | −9.3% | 0.0% | −12.7% | −15.4% |

The other members' figures are from their records after the family rerun; `time-series-momentum-long-nofut` starts in 1994, nine years earlier. Mean gross exposure was 52%, and the book held at least one fund in 88% of periods. Costs summed to 3.5% of capital over 23 years and took 4% of the Sharpe ratio before costs. The excess Sharpe ratio over bills is 0.017 a period.

**Returns by year, against bills.** The rule earned well in the rallies that `time-series-momentum-bonds` missed by being short: +11.0% in 2008 (bills +1.5%), +7.7% in 2011, +3.1% in 2014, +7.8% in 2019 and +2.4% in 2020. But it did not step aside in time for the 2022 bear market: it made −0.6% against bills' +2.0%. HYG and AGG still had a 12-month total return above bills in early 2022, and the long-or-short member, which shorted them, made +16.2% that year. After 2022, with bills at 4–5%, the book earned less than bills in 2023, 2024 and 2026 and the same in 2025. A bond fund must beat a high bill rate to be held, and when it does it barely earns its slot.

**The thesis held on what it stated, and its expected verdict came true.** The mean excess over cash after costs and tax is positive. The net Sharpe ratio, +0.28, is above `time-series-momentum-bonds`'s +0.14. The maximum drawdown, −9.3%, is under a quarter of TLT and IEF's −39%. Costs are 4% of the Sharpe ratio, under the third. As expected before the test, the deflated Sharpe ratio fails: the excess over bills is about 1% a year, too small to survive 25 trials.

**After the source (Moskowitz, Ooi and Pedersen's sample end, 2009-12-31).** The mean excess over cash is +0.000051 a period before the date (1,616 periods) and +0.000036 after it (4,261 periods). The edge held after the source, but at about two thirds of its size before it.

## What it did without

- **A long bond sample.** The funds start in 2002, so the sample has one bond bear market, 2022, and the rule did not avoid it. Total-return indices from FRED would reach back past 1981; they are recorded under `wanted`.
- **The bills that a year earned.** The signal subtracts the mean of the bill rate over the last 252 values, a proxy for a year's bill return, as in `time-series-momentum-bonds`.
- **IEF's and AGG's quoted spreads.** The harness estimates them from daily ranges (#1838). Costs take 4% of the Sharpe ratio, so the quoted spreads would not change the verdict.
- **Independent bets.** Three of the four funds are bets on Treasury duration, so the book has few independent bets. The 25% cap makes each fund a quarter of the book, so inverse-volatility weights had little effect.

## The family

The family's 24 other trials were rerun with this one (`--family`), so each record counts 25 trials. No member's verdict changed: each was rejected already.

## Literature issues opened

None. Its sources are reviewed already (`docs/literature/time-series-momentum.md`, `docs/literature/time-series-momentum-is-it-there.md`).
