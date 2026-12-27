# Commodity ETFs while expected inflation and their own trend both rise

Draw `draw-1202170651`: a revision draw for a monthly strategy in the commodities market, revising `commodities-breakeven-trend`. This thesis was written before any test.

## In brief

- **Claim:** Rising expected inflation helps commodities only when the commodity itself is rising.
- **Rule:** Each month, hold each of DBA, DBB, DBE, GLD and SLV, a fifth each, while the 10-year breakeven rate has risen over 63 days and the fund's 252-day return is above zero, else bills.
- **Result:** Sharpe +0.08 against the benchmark's +0.30 from 2005 to 2026, with a drawdown of 28% against 55%; rejected.

## What failed in `commodities-breakeven-trend`

It held DBA, DBB, DBE, GLD and SLV in equal shares while the 10-year breakeven inflation rate had risen over 63 daily values. It was rejected narrowly: a deflated Sharpe ratio of 0.947 against 0.95, and a net Sharpe ratio of 0.35 against 0.38 for 1/N. It stepped aside in late 2008, as designed. But its worst drawdown, -42.7%, ran from April 2011 to January 2016: the long commodity slide, when the breakeven rate turned up often enough to keep it buying funds that were falling. And it held all five funds or none, whatever each fund was doing.

## The claim

Rising expected inflation is good for commodities only when the commodity itself is going up. So hold each fund only while both hold: the breakeven rate has risen over 63 daily values, and the fund's own return over 252 days is above 0. Funds that fail either test earn bills. This keeps the 2008 exit and adds a second exit for each fund in a slide like 2011 to 2016, so its Sharpe ratio is above both the parent's and 1/N's.

## The mechanism

The breakeven rate measures what bond markets expect for inflation, and moves with oil. In 2011 to 2016, metals and farm prices fell on supply and a strong dollar, not on inflation news, so the breakeven signal didn't see their slide. A fund's own 12-month trend does: time-series momentum in commodities is well documented, and it switches a falling fund out. The ones who lose are holders who keep a falling commodity because the inflation outlook looks good.

## The sources

- Gorton and Rouwenhorst (2006), as in the parent: commodity futures pay off in inflation.
- Moskowitz, Ooi and Pedersen (2012), time-series momentum: a futures contract's own 12-month return predicts its next month's, commodities included. Reviewed in the registry's time-series momentum units (`time-series-momentum-etf`).
- `commodities-breakeven-trend`: the parent, and its measured drawdown from 2011 to 2016.

## The exact rule

- Tickers: DBA, DBB, DBE, GLD and SLV, as in the parent.
- Horizon: monthly.
- Hold a fund while `difference(series(fred.T10YIE), lag(series(fred.T10YIE), window)) > $zero` and `return(price, trend) > $zero`, with `window: 63` and `trend: 252`.
- Sizing: equal weights, long, with `cap: 0.2`. `weights: equal` shares the book among the funds held, and the cap keeps each at a fifth, so a fund that fails leaves its fifth in bills.
- Benchmark: 1/N of the five held long, as in the parent.
- Family: `commodities-breakeven-trend`. This is trial 2.

## The result expected, and what refutes it

Expected: a drawdown in 2011 to 2016 much smaller than the parent's -42.7%, and a net Sharpe ratio above the parent's 0.35 and 1/N's 0.38.

Refuted if the net Sharpe ratio is at or below 1/N's, or the deflated Sharpe ratio, over the family's 2 trials, is below the harness's level.

## The result

Rejected. Run on Yahoo's daily prices to 2026-12-01, with the breakeven rate from FRED's vintages, idle cash at the three-month bill rate and UK tax. The parent was rerun beside it, so both are judged over the family's 2 trials. Sharpe ratios are a year's and over the bill rate, as the harness shows them since #1455.

| Metric | This revision, net | `commodities-breakeven-trend`, net | 1/N of the five |
| --- | --- | --- | --- |
| A year | +2.1% | +3.5% | +4.8% |
| Volatility | 8.8% | 12.4% | — |
| Sharpe ratio, over bills | +0.08 | +0.19 | — |
| Max drawdown | -28.0% | -42.7% | -59.0% |
| Deflated Sharpe ratio, 2 trials | 0.875 | 0.929 | — |

- StepM doesn't reject a zero alpha, and the mean excess over 1/N is below 0 for both.
- **The trend test did what the thesis said in the slide.** From 2011-04-29 to 2016-01-15, the parent's worst span, this revision lost 20.1% against the parent's 42.6%. Its yearly losses in 2013 to 2015 were 1%, 4% and 2%, against the parent's 12%, 2% and 12%.
- **It gave up more in the rebounds than it saved.** In 2009 it made 5%, against the parent's 34%: a likely reason, not measured here, is that the funds' 12-month returns stayed negative for months after the 2008 fall, so it held bills through much of the recovery. It is in the market 47.5% of the time, against 53.7%.
- Its worst drawdown, -28.0%, is now from 2026-05-12 to 2026-11-24: a recent fall that the 12-month trend was too slow to leave.
- Adding the parent to a family of 2 trials lowers the parent's deflated Sharpe ratio from 0.947 to 0.929.

Refuted. Its Sharpe ratio over bills, 0.08, is below the parent's 0.19, and its mean excess over 1/N is below 0. A second exit made the drawdown smaller, as expected, but a 12-month trend reenters late, and the late reentry cost more than the exits saved.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-16, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.04% | +2.11% |
| Sharpe ratio, net | +0.071 | +0.078 |
| Maximum drawdown | -28.0% | -27.8% |
| Costs, of capital | 15.5% | 13.4% |
| Deflated Sharpe ratio | 0.491 | 0.505 |

The verdict does not change.
