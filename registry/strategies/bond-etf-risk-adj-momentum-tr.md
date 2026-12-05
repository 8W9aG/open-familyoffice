# Weekly risk-adjusted dual momentum across bond ETFs, on total return

Draw `draw-1205000549`: a revise draw for a weekly strategy in the bonds market. It revises `bond-etf-risk-adj-momentum` (family `bond-etf-risk-adj-momentum`) and does #1263 for that unit. This thesis is committed before any test.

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
- #1251 and #1263: the total-return price input, and the request to move the bond-fund momentum strategies onto it.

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
