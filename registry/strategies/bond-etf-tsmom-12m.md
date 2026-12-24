# Weekly 12-month time-series momentum across bond ETFs

Draw `draw-1209203316`: a revise draw for a weekly strategy in the bonds market. It revises `bond-etf-risk-adj-momentum`, and it is the third trial in that family, after the parent and `bond-etf-risk-adj-momentum-tr`. This thesis is committed before any test.

## In brief

- **Claim:** Holding every bond ETF whose 12-month total return beats bills, with no rank and no cap, fixes the family's low exposure to long Treasuries.
- **Rule:** Each week, hold in equal shares each of AGG, IEF, HYG and TLT whose 12-month total return is above bills' over the same year, else bills.
- **Result:** Sharpe +0.20 against buy and hold's +0.15 from 2003 to 2026, with a drawdown of 17% against 38%; rejected.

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

## The result

The test: `scripts/backtest.py bond-etf-tsmom-12m`, on Yahoo Finance daily bars for `AGG`, `IEF`, `HYG` and `TLT` from 2003-08-05 to 2026-12-08 (5,874 periods), with a weekly rebalance. The first year of bars is the 252-bar window. Idle cash earns FRED's three-month bill rate (`DTB3`). IBKR costs apply. The returns are before UK tax. The benchmark is buy and hold, which holds `IEF` and `TLT` only, because `AGG` and `HYG` list later (#1184). The Sharpe ratios are over the bills (#1562). Then `--family` reran the two earlier trials, so that each record counts the family's three trials. Both stay rejected.

**Verdict label: rejected.** It failed three gating checks:

- **Deflated Sharpe ratio:** DSR 0.799 against 0.95, over 3 trials.
- **StepM:** at a family-wise error of 10%, it does not reject zero alpha.
- **Excess after costs and tax:** −0.000015 a period against buy and hold.

It passed position (87.4% mean gross exposure and time in market), trading speed (costs took 13% of the Sharpe ratio before costs, inside Carver's third) and the competitor check (+0.000015 a period over `AGG`). It didn't qualify for the shared pool (in-market PSR 0.836 against 0.95).

| Metric | This unit, net | `-tr`, net | The parent, net | Buy and hold (`IEF`, `TLT`) | `1/N` |
| --- | --- | --- | --- | --- | --- |
| A year | +2.9% | +2.9% | +2.5% | +2.8% | +2.8% |
| Volatility | 6.3% | 6.0% | 6.3% | 10.3% | — |
| Sharpe ratio, over bills | +0.20 | +0.20 | +0.14 | +0.15 | +0.18 |
| Max drawdown | −16.5% | −14.2% | −11.7% | −37.8% | −26.3% |
| Time in market | 87.4% | 89.1% | 73.3% | — | — |
| DSR, over 3 trials | 0.799 | 0.805 | 0.717 | — | — |

The figures for `-tr` and the parent are from their reruns in this PR. Their start is 2003-02-04, six months before this unit's, so their buy and hold differs a little (+2.7% a year, Sharpe +0.14).

Net return by period, from the `series` in each record:

| Period | This unit | `-tr` | The parent | Buy and hold |
| --- | --- | --- | --- | --- |
| 2003–2007 | +11.5% | +7.6% | +5.5% | +27.9% |
| 2008–2009 | +11.0% | +22.4% | +15.8% | +6.2% |
| 2010–2020 | +62.4% | +37.2% | +40.9% | +93.5% |
| 2021–2023 | −6.1% | +1.9% | −1.4% | −24.9% |
| 2024–2026 | +2.8% | +6.2% | +6.7% | −3.5% |

**After the source.** After the source's sample end (2009-12-31, 4,259 periods), the mean excess over buy and hold is above zero (+0.001% a period). The Sharpe ratio is +0.51 against buy and hold's +0.24, on the record's raw returns. Before that date, the mean excess is below zero (−0.006% a period). So the loss to buy and hold comes from 2003 to 2009, when the rule held less duration than `IEF` and `TLT` in a period when they rose.

**The thesis was refuted.** The change did what it was for in the long fall in rates: from 2010 to 2020, the rule returned +62% against `-tr`'s +37%, which is two-thirds of buy and hold's +94%, not less than half. But this cost the protection that the rank gave. From 2008 to 2009 and from 2021 to 2023, the rule gave back 11 and 8 points against `-tr`, because a 12-month signal leaves a fund later than a six-month signal does. The two effects cancel: the return a year and the Sharpe ratio are the same as `-tr`'s, and the drawdown is larger. Time in market (87%) didn't rise above `-tr`'s, because the bar of bills' return keeps more funds out than a bar of zero. The volatility stayed at 6.3%, not between 6% and 10%. Two of the refutation conditions were met: the mean excess over buy and hold after costs and tax is below zero, and the DSR is below 0.95.

The family has now tried two lookbacks, two signals and two kinds of sizing, and each trial has a Sharpe ratio over bills between +0.14 and +0.20. Each trial has had a drawdown much smaller than buy and hold's, and none has had a higher mean return. A rule that holds bond ETFs only in their trends seems to cut risk, not to add return. A revision that wants to beat buy and hold on return needs another source of return, not another filter on these four funds.

## What it did without

- **The source's volatility scaling.** Moskowitz, Ooi and Pedersen scale each position to 40% volatility a year, with leverage. This rule holds equal shares with no leverage, so `TLT` adds more of the risk than `AGG` does, and the book's volatility stays far below 40%.
- **Futures.** The source uses government bond futures, whose return is an excess return by design. The ETFs' total return includes the bill rate, so the rule compares it with the mean of `DTB3` over the window. That mean is an approximation of the bills' return over the year, not the compound return.
- **A full four-fund history before 2007 (#1184).** `AGG` lists in September 2003 and `HYG` in April 2007, so the first years choose among two or three funds, and buy and hold holds only `IEF` and `TLT`.

## Literature issues opened

None. The source has a review in `docs/literature/time-series-momentum.md`, and the earlier trials' sources have reviews or open issues (#1249, #1250).
