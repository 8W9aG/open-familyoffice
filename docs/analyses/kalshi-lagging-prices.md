# Do Kalshi's petrol and mortgage markets lag public prices? (2026-12-27)

`kalshi-gdp-stock-quarter` is proven out of sample. It works because a prediction market is slow to take in what a deeper market shows (Wolfers and Zitzewitz, 2004). This page tests two weekly markets with the same mechanism. It was committed before any quote was pulled, except one sample of each series to see its form.

## The rules, fixed before the test

| | K1, petrol | K2, mortgages |
| --- | --- | --- |
| Market | `KXAAAGASW`: AAA's national average on a Monday | `KXFRM`: Freddie Mac's 30-year rate on a Thursday |
| Decision | The Monday before, 17:00 in New York | The day before, 17:00 in New York |
| Forecast of the change | A regression on the last change and on the changes of the RBOB future over the last week and each of the two weeks before | A regression on the change of the 10-year yield's average over the week, and on the last gap between the mortgage rate and that average, less the gap's mean over 52 weeks |
| Fitted on | The EIA's weekly price (`GASREGW`), last 260 weeks | The rate itself (`MORTGAGE30US`), last 260 weeks |
| Error's size | The forecast's own past errors on AAA's price, from 26 weeks on | The regression's errors in the last 52 weeks |

- **The chance** of each contract comes from a normal distribution with that forecast and error.
- **The price** is the real quote: buy yes at the ask, or no at one less the bid, from the last hourly candle that ends by the decision. A quote counts when its spread is at most 10c and its price is from 5c to 95c.
- **The bet:** when the chance less the price and the fee is over 5 points. The fee is 0.07·p·(1 − p). Each bet is 1% of the bankroll, on at most the five largest edges of an event, held to settlement.
- **Out of sample:** every date is after the source's.
- **P7:** the best portfolio (+1.63 from 2018) with K1 and K2, whatever their results. Each joins after a year of its own returns, by the same past-only sizes.

## What would refute it

A rule fails when its return a bet is not above 0 by two standard errors, clustered by event.
