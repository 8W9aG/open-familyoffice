# Time-series momentum on six commodity funds, capped at a third, with a 10-month moving-average filter

A new trial in the `time-series-momentum` family, from `draw-1211210751`, a revise draw on `time-series-momentum-long-capped-trend` in the commodities market at the monthly horizon. Every earlier unit stays published unchanged. This thesis was written before any test.

## What failed in `time-series-momentum-long-capped-trend`

That unit held those of SPY, TLT, GLD, USO, EURUSD and BTC-USD whose 252-day return was above zero, weighted inverse to their 252-bar volatility and each capped at a third. Its write-up records a net Sharpe ratio of +0.54 against 1/N's +0.66 from each listing, a negative mean excess over its benchmark, and a deflated Sharpe ratio below the level. After the source's sample end in 2009, its Sharpe ratio was 0.75 against the benchmark's 0.79, so the edge didn't hold out of sample. Its verdict is rejected.

Two things in it bear on commodities:

- Its only commodity funds were GLD and USO. USO pays the roll of front-month crude, which is often in contango, so a year of a falling USO price is partly a cost of holding and not a trend.
- A 252-day return reads only the first and the last price of the year. It turns late after a peak: a fund can fall for months and still be above its price of a year earlier. The family's commodity trials all use that signal or a vote that includes it (`time-series-momentum-long-commodities`, `-vol-target`, `-commodities-vote`), and all are rejected.

## The claim

On six commodity funds, a filter on the price against its 10-month (210-weekday) mean, with the parent's sizing (inverse to 252-bar volatility, each capped at a third, the rest in bills), earns a higher net Sharpe ratio than 1/N of the same six funds, and a higher one than `time-series-momentum-long-commodities`, the family's 252-day-return rule on commodity funds.

## The mechanism

A moving average weights every price in the window, so after a peak it falls below the price sooner than the 252-day return turns negative. Commodity funds have long falls (2008, 2011 to 2015, 2020) with high volatility, so an earlier exit should avoid more of each fall. Those who lose to it are holders who keep a commodity through a long fall, such as passive index investors, whose rolls and rebalancing sell late.

The cost is more whipsaw in flat markets: the price crosses its mean more often than the 252-day return changes sign.

## The sources

- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: the family's main source, for trend in commodities. Its sample ends in 2009, and it was published in 2012. The spec's `source` names it, so the harness splits at 2009.
- Hurst, Ooi and Pedersen (2017), reviewed in `docs/literature/century-of-trend-following.md`, for trend in 29 commodities.
- Faber, "A Quantitative Approach to Tactical Asset Allocation", *Journal of Wealth Management* (2007), for the 10-month moving-average filter on asset classes that include commodities. I couldn't read it: SSRN refused the fetch. So this thesis gives it no sample end and no publication date, and a literature issue asks for its review.

## What the dependency graph says

None of the six funds has a research report in `docs/tickers/`, and `registry/graphs/all.json` holds only the build's counts. The rule uses no graph edge, and names none.

## The exact rule

- **Tickers:** GLD, SLV, USO, DBA, DBB and DBE. Their prices start from 2004 to 2007, so each fund can be held only once it has 252 bars.
- **Each month,** hold each fund whose last weekday close is above the mean of its last 210 weekday closes (`window: 210`, about 10 months).
- **Sizing:** the held funds are weighted inverse to their volatility over the last 252 weekday bars, scaled to a gross of 1, and each share is capped at a third (`third: 0.3333`). The rest stays in bills.
- **Benchmark:** 1/N of the six, the harness's default.
- `family: time-series-momentum`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above 1/N's over the same span, above `time-series-momentum-long-commodities`'s +0.26, and a drawdown shallower than 1/N's.

Refuted if the net Sharpe ratio is at or below 1/N's, or at or below +0.26.
