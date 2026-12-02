# Commodity ETFs while expected inflation and their own trend both rise

Draw `draw-1202170651`: a revision draw for a monthly strategy in the commodities market, revising `commodities-breakeven-trend`. This thesis was written before any test.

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
