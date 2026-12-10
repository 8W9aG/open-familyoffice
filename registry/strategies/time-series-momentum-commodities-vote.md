# Long-only trend vote in commodity ETFs

## What failed in `time-series-momentum-long-trend`

`time-series-momentum-long-trend` held each of SPY, TLT, GLD, USO, EURUSD and BTC-USD when its 252-bar return was above zero. Its net Sharpe ratio was +0.43, against +0.66 for 1/N of the six, so it is rejected. Three things failed:

- **The universe drifts up.** Five of the six assets rose over the sample, so the filter mostly took the book out of assets that then rose. A long-only trend rule can add value only where holding the asset doesn't earn much.
- **The 12-month filter turns late.** It moves to bills a year into a fall, and back only a year into a rise. The filter cut the drawdown by ten points but lifted the Sharpe ratio by less than 0.01.
- **The edge didn't hold after the source.** After 2020 its net Sharpe ratio was 0.28, against 0.77 for the benchmark.

`time-series-momentum-long-commodities` moved the 12-month rule to commodity ETFs, where holding the asset earns little. Its net Sharpe ratio was +0.26 from 2005 to 2026, with a drawdown of −38.2%, and it is rejected too. It kept the 12-month signal, which turns late.

## The claim

In commodity ETFs, a long-only vote of 1-, 3- and 12-month trends times the assets better than the 12-month trend alone, and better than holding them. It gives a higher net Sharpe ratio than both `time-series-momentum-long-commodities` and 1/N of the same five ETFs, with a shallower drawdown than 1/N.

## The mechanism

Commodity prices trend because supply responds slowly to a shock: a mine, a harvest or a refinery takes months to change output, so a shortage or a glut lasts. Commodity buyers who hedge, and index funds that hold a fixed weight, don't trade on the trend, so the price adjusts over months, not at once. A long-only book that holds a commodity in its uptrend, and holds bills in its downtrend, earns part of that move. Those who lose to it are the holders who stay through a long fall, such as the commodity funds in 2008 and from 2014 to 2015.

Commodity trends are shorter than equity trends, and the 12-month signal moves to bills only a year into a fall. A vote of three lookbacks turns sooner: two of 1-, 3- and 12-month returns turn negative within a few months of a top. Hurst, Ooi and Pedersen (2017) use the equal mix of the three lookbacks.

## The sources

- Hurst, Ooi and Pedersen (2017), reviewed in `docs/literature/century-of-trend-following.md`. Its sample ends in 2016, and it was published in 2017. It mixes 1-, 3- and 12-month trends in each market, commodities among them.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: a long-only commodity index earned 3.67% a year in the decade after it was published, with a t-statistic of 0.76. So holding commodities earns little, and that is where a long-only trend rule can add value.
- `time-series-momentum-long-trend` and `time-series-momentum-long-commodities`, whose runs are above. `time-series-momentum-futures-vote` used the same vote in eight CME futures.

## What the dependency graph says

GLD, SLV, DBA, DBB and DBE have no report in `docs/tickers/`, so this write-up has no section 3 to read. The rule uses each asset's own past prices, and uses no edge of the graph.

## The exact rule

At the start of each month, for each of GLD, SLV, DBA, DBB and DBE:

- Take its returns over the last 21, 63 and 252 weekday bars.
- Hold it long when two or more of the three returns are above zero.

Weight the assets that are held inverse to their volatility over the last 63 weekday bars, and cap each at 25%. The rest of the book earns three-month bill interest. The universe, the volatility window and the cap are those of `time-series-momentum-long-commodities`, so that the vote is the only change. `family: time-series-momentum`. The benchmark is buy and hold of the five, with 1/N.

Parameters: `fast: 21`, `medium: 63`, `slow: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `time-series-momentum-long-commodities`'s +0.26 and above 1/N's, with a drawdown shallower than 1/N's.

Refuted if the net Sharpe ratio is at or below +0.26, or at or below 1/N's, or the drawdown is as deep as 1/N's or deeper.
