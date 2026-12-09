# Weekly 12-month time-series momentum across bond ETFs

Draw `draw-1209203316`: a revise draw for a weekly strategy in the bonds market. It revises `bond-etf-risk-adj-momentum`, and it is the third trial in that family, after the parent and `bond-etf-risk-adj-momentum-tr`. This thesis is committed before any test.

## The claim

Each week, hold in equal shares every one of `AGG`, `IEF`, `HYG` and `TLT` whose total return over the last 12 months (252 bars, with dividends reinvested) is above what three-month bills paid over the same 12 months. When none qualifies, hold bills. This rule has no cross-sectional rank and no cap on each share. From 2003 to 2026, it should have a higher mean return after costs and UK tax than buy and hold, and a smaller maximum drawdown.

## What failed before, and what this changes

Both earlier trials were rejected for the same reasons. Their mean excess over buy and hold, after costs and tax, was below zero, and the DSR was below 0.95. The two write-ups give the cause:

- **The rank chose the funds with the least risk.** The score was the six-month return divided by the six-month volatility, so `AGG` (about 4% volatility a year) ranked above `TLT` (about 15%) at an equal return. The book ran at about 6% volatility against buy and hold's 10.5%. Buy and hold here holds `IEF` and `TLT`, which have the longest duration of the four funds.
- **The cap of 0.5 left cash idle.** When only one fund qualified, half the book stayed in bills. Time in market was 73% for the parent and 89% for `-tr`.
- **It lost in the long fall in rates.** From 2010 to 2020, the `-tr` trial returned +37% and buy and hold +95%. The rule held `TLT` only part of the time.

This revision removes the rank and the cap. Every fund with a positive trend is held, in equal shares, and the qualifying funds hold the full book. So `TLT` and `IEF` stay in the book through a long trend down in yields, and the book moves to bills only when every fund's trend is negative. The lookback goes from six months to 12, which is the main case in the source. A longer lookback also changes the signal less often in a slow trend.

## The mechanism

Moskowitz, Ooi and Pedersen (2012) find that in each of 13 government bond futures, the sign of the past 12 months' excess return predicts the next month's return. They give two causes: investors underreact to news at first, and then overreact later. In bonds, policy rates change slowly, over cycles of several quarters, and insurers, pension funds and index mandates change their duration slowly. So a fall in yields that started months ago often continues.

The people who lose to the rule are holders who keep long duration or high-yield credit through a long rise in yields or a long widening of credit spreads, such as in 2022 or 2008.

The comparison with bills, not with zero, is the source's signal: the sign of the excess return. A bond fund that has returned less than bills over a year has a negative term premium or credit premium in that year.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. The review gives the sample as 1965 to 2009, and the publication as 2012. The review gives no exact day for either, so the spec gives the years: `sample_end: 2009` and `published: 2012`. The source tests futures, not ETFs, and it scales each position to 40% volatility. This rule doesn't do either of these.
- The two earlier trials in this family: `registry/strategies/bond-etf-risk-adj-momentum.md` and `registry/strategies/bond-etf-risk-adj-momentum-tr.md`. This revision was chosen after their results were known, so it is not blind to them. The family's DSR counts all three trials.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG` and `TLT`, daily bars from Yahoo Finance.
- Dataset: FRED's three-month bill rate, `DTB3`, in percent a year.
- Horizon: `weekly`. The rule acts once each week, on daily bars.
- Parameters: `window: 252`, `hundred: 100`.
- Condition (`when`): `return(price(dividends: reinvested), window) > mean(series(fred.DTB3), window) / hundred`. The right side is the mean bill rate over the last 252 values, as a fraction. This is approximately the bills' return over the last year. It is not exact, because DTB3 is a discount rate, and the mean of a rate is not its compound return.
- Score: `return(price(dividends: reinvested), window)`. With equal weights and no `top`, the score doesn't change the weights.
- Sizing: `weights: equal`, `side: long`, no `top` and no `cap`. Each qualifying fund holds 1/k of the book when k funds qualify, and bills hold the book when none qualifies.
- Benchmark: the default, buy and hold.

## The result expected, and what refutes it

Expected: time in market above 89% (the `-tr` trial's figure), and a volatility between the `-tr` trial's 6.0% and buy and hold's 10.5%. A mean excess over buy and hold after costs and tax above zero. A maximum drawdown well below buy and hold's 39%. A DSR at or above 0.95 over the family's three trials. Costs inside Carver's limit of a third of the Sharpe ratio before costs.

Refuted if the mean excess over buy and hold, after costs and tax, is at or below zero. Also refuted if the DSR is below 0.95, or if the net return from 2010 to 2020 is again below half of buy and hold's. That would show that even a full 12-month trend rule doesn't keep long Treasuries through a long fall in yields.
