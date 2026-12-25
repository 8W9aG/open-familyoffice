# Weekly risk-adjusted dual momentum across bond ETFs, on total return

Draw `draw-1205000549`: a revise draw for a weekly strategy in the bonds market. It revises `bond-etf-risk-adj-momentum` (family `bond-etf-risk-adj-momentum`) and does #1263 for that unit. This thesis is committed before any test.

## In brief

- **Claim:** Ranking bond ETFs on total return, coupons included, fixes the parent's signal and lets volatility-scaled momentum beat holding the funds.
- **Rule:** Each week, hold up to the top two of AGG, IEF, HYG and TLT by six-month total return over volatility, 50% each, if that return is above zero, else bills.
- **Result:** Sharpe +0.19 against buy and hold's +0.21 from 2003 to 2026, with a drawdown of 14% against 26%; rejected.

## The claim

The rule of `bond-etf-risk-adj-momentum`, with one change: its momentum, its volatility and its trend gate read each fund's total-return level (`price: {dividends: reinvested}`, #1251), not the close alone. Each week, the rule holds up to the top two of `AGG`, `IEF`, `HYG` and `TLT` by six-month total return over six-month volatility, at 50% each, when their six-month total return is above zero. Any share left earns three-month bills. On this signal, the rule earns more than the parent and beats buy and hold of the same funds after costs and UK tax.

## What failed in the parent

The parent was rejected under decision rule version 6 (#1562), with a DSR of 0.760, and failed the StepM and excess-after-costs checks. Its excess over buy and hold was −0.000024 a period. Its write-up found the main cause: `price` read the close without the coupons, but the harness paid the coupons. Bond funds pay most of their return as monthly distributions (`HYG` about 6%–8% a year, the Treasury funds about 2%–5%). So a fund whose close was flat while it paid coupons failed the gate `return > 0`, and the rule ranked the high-coupon `HYG` and `AGG` below `TLT`. The rule held bills 36% of the time. A gross check on Yahoo's `Adj Close` in the parent's write-up gave, in 2007–2026, +4.33% a year and Sharpe +0.77 on total return, against +3.61% and +0.61 on the close, and +3.60% and +0.57 for `1/N`.

## The mechanism

The same as the parent's. Bond returns follow two slow factors, the policy-rate cycle (duration: `TLT`, `IEF`, `AGG`) and the credit cycle (`HYG`). Both trend over months, because central banks move rates in steps and insurers, pension funds and index mandates change duration and credit slowly (Moskowitz, Ooi & Pedersen 2012; Asness, Moskowitz & Pedersen 2013; Jostova et al. 2013). In a flight to safety, Treasuries rise while credit falls (Baele et al. 2020), so the ranking rotates between them. In a rate shock such as 2022, all four fall, and the gate moves the book to bills. Volatility scaling stops the rule from choosing `TLT` each time rates fall a little.

The change makes the signal measure what the holder earns. A bond fund's carry is its coupon. A momentum signal that omits the coupon calls carry a flat trend and sends the book to bills, which earn less. With the coupon, the gate leaves the funds only when their total return falls, which is the drawdown the gate is for. Those who lose to the rule are holders who keep long duration through a tightening cycle, or high yield through a widening of spreads.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`).
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985 (`docs/literature/value-momentum-everywhere.md`).
- Jostova, G., Nikolova, S., Philipov, A. and Stahel, C. W. (2013). Momentum in corporate bond returns. *Review of Financial Studies* 26(7), 1649–1693 (#1249).
- Baele, L., Bekaert, G., Inghelbrecht, K. and Wei, M. (2020). Flights to safety. *Review of Financial Studies* 33(2), 689–746 (#1250).
- Issues #1251 and #1263: the total-return price input, and the request to move the bond-fund momentum strategies onto it.

No single source gives this rule, so the spec sets no `source` and the backtest has no out-of-sample split at a source date. The parent's write-up already measured the change in gross terms on `Adj Close`, so this trial is not blind to it. The DSR counts it as the family's second trial.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG`, `TLT`, daily bars from Yahoo Finance.
- Horizon: `weekly`.
- Parameters: `window: 126`, `zero: 0`, `top: 2`, `cap: 0.5`, all as in the parent.
- Score: `ratio(return(price{dividends: reinvested}, 126), volatility(price{dividends: reinvested}, 126))`.
- Gate: `return(price{dividends: reinvested}, 126) > 0`.
- Sizing: `weights: equal`, `side: long`, `top: 2`, `cap: 0.5`. One fund that passes the gate gets 50% and bills get 50%. No fund that passes gives 100% bills.
- Benchmark: the harness's default, as for the parent.

## The result expected, and what refutes it

Expected: more time in the market than the parent's 71.8% and more mean exposure than its 63.6%. A higher net Sharpe than the parent's +0.43, with a maximum drawdown still under half of buy and hold's. Positive excess over buy and hold after costs and tax, and a pass of the trading-speed check.

Refuted if the net excess over buy and hold after costs and tax is at or below zero, or if the net Sharpe is not above the parent's. The verdict label comes from the harness. A DSR under 0.95 over the family's trials rejects it, whatever the other checks give.

## The result

The test: `scripts/backtest.py bond-etf-risk-adj-momentum-tr`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG` and `TLT` from 2003-02-04 to 2026-12-04 (5,998 periods), with a weekly rebalance. Idle cash earns FRED's three-month bill rate (`DTB3`). IBKR costs apply. The returns are before UK tax. The benchmark is buy and hold, which holds `IEF` and `TLT` only, because `AGG` and `HYG` list later (#1184). The Sharpe ratios are over the bills, as decision rule version 6 takes them (#1562). Then `--family` reran the parent, so that each record counts the family's two trials.

**Verdict label: rejected.** It failed three gating checks:

- **Deflated Sharpe ratio:** DSR 0.813 against 0.95, over 2 trials.
- **StepM:** at a family-wise error of 10%, it does not reject zero alpha.
- **Excess after costs and tax:** −0.000008 a period against buy and hold.

It passed position (80.4% mean gross exposure, 89.1% time in market), trading speed (costs took 16% of the Sharpe before costs, inside Carver's third) and the competitor check (+0.000017 a period over `AGG`).

| Metric | This unit, net | The parent, net | Buy and hold (`IEF`, `TLT`) | `1/N` |
| --- | --- | --- | --- | --- |
| Total | +95.4% | +81.0% | +87.7% | — |
| A year | +2.9% | +2.5% | +2.7% | +2.7% |
| Volatility | 6.0% | 6.3% | 10.5% | — |
| Sharpe ratio, over bills | +0.20 | +0.14 | +0.13 | +0.43 |
| Max drawdown | −14.2% | −11.7% | −38.9% | −26.3% |
| Time in market | 89.1% | 73.3% | — | — |
| DSR | 0.813 | 0.760 | — | — |

Net return by period, against buy and hold (from the `series` in each record):

| Period | This unit | The parent | Buy and hold |
| --- | --- | --- | --- |
| 2003–2007 | +7.6% | +5.5% | +26.7% |
| 2008–2009 | +22.4% | +15.8% | +6.1% |
| 2010–2020 | +37.2% | +40.9% | +95.2% |
| 2021–2023 | +1.9% | −1.4% | −25.9% |
| 2024–2026 | +6.1% | +6.7% | −3.5% |

**The thesis held in part, and its refutation condition was met.** The change did what the parent's write-up predicted. Time in market rose from 73% to 89%, the return rose by 0.4 points a year, the Sharpe over bills rose from +0.14 to +0.20, and the DSR rose from 0.760 to 0.813. The gain came mostly in 2008–2009 and 2021–2023, when the rule held `HYG` or `AGG` on their coupons in place of bills. But the net excess over buy and hold is still below zero (−0.000008 a period), which the thesis named as a refutation. The rule trails buy and hold in the long 2010–2020 fall in rates, when long Treasuries rose most and the rule held them only part of the time. The net return a year (+2.9%) is above buy and hold's (+2.7%) and `1/N`'s (+2.7%), but the gating check is on the mean excess a period, after tax, and that is below zero. The rule's case is its drawdown, 14% against 39%, not its return.

## What it did without

- **A full four-fund history before 2007 (#1184).** `AGG` lists in September 2003 and `HYG` in April 2007, so the first years choose among two or three funds, and buy and hold holds only `IEF` and `TLT`.
- **The full papers** of Jostova et al. (2013) and Baele et al. (2020). #1249 and #1250 ask for their reviews.
- **A source date.** No source gives this rule, so there is no out-of-sample span after a source's sample end. The parent's write-up had measured this change in gross terms before this trial, so the trial is not blind to it.

## Literature issues opened

None. Each source the thesis cites has a review in `docs/literature/` or an open issue (#1249, #1250).
