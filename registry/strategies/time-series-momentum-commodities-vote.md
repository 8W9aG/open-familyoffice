# Long-only trend vote in commodity ETFs

## In brief

- **Claim:** In commodity ETFs, a long-only vote of 1-, 3- and 12-month trends times the assets better than the 12-month trend and than holding them.
- **Rule:** Each month, hold each of GLD, SLV, DBA, DBB and DBE long if two of its 21-, 63- and 252-day returns are positive, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Sharpe +0.15 against buy and hold's +0.30 from 2005 to 2026, with a drawdown of 52% against 55%; rejected.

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

GLD, SLV, DBA, DBB and DBE have no report in `docs/tickers/`, so this write-up has no section 4 to read. The rule uses each asset's own past prices, and uses no edge of the graph.

## The exact rule

At the start of each month, for each of GLD, SLV, DBA, DBB and DBE:

- Take its returns over the last 21, 63 and 252 weekday bars.
- Hold it long when two or more of the three returns are above zero.

Weight the assets that are held inverse to their volatility over the last 63 weekday bars, and cap each at 25%. The rest of the book earns three-month bill interest. The universe, the volatility window and the cap are those of `time-series-momentum-long-commodities`, so that the vote is the only change. `family: time-series-momentum`. The benchmark is buy and hold of the five, with 1/N.

Parameters: `fast: 21`, `medium: 63`, `slow: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `time-series-momentum-long-commodities`'s +0.26 and above 1/N's, with a drawdown shallower than 1/N's.

Refuted if the net Sharpe ratio is at or below +0.26, or at or below 1/N's, or the drawdown is as deep as 1/N's or deeper.

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-commodities-vote --family`, on Yahoo's prices from 2005-12-02 to 2026-12-09 (5,287 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.096 against the level 0.95, over the family's 21 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000308 a period.

| Metric | This trial, net | `time-series-momentum-long-commodities`, net | Buy and hold (GLD only until the others list, #1184) | 1/N, from each listing |
| --- | --- | --- | --- | --- |
| Total | +82.6% | +138.1% | +601.4% | |
| A year | +2.9% | +4.2% | +9.7% | +4.9% |
| Volatility | 11.2% | 11.8% | 18.6% | |
| Sharpe ratio | +0.15 | +0.26 | +0.50 | +0.26 |
| Max drawdown | −51.8% | −38.2% | −45.6% | −59.0% |

Time in market was 91.7% and the mean gross exposure was 56.6%. Costs came to 26.1% of capital, 24% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover was 1.73% a rebalance, twice the 0.83% of `time-series-momentum-long-commodities`. Capital efficiency was 0.031. The worst drawdown ran from April 2011, at silver's top, to June 2019.

**After the source.** Hurst, Ooi and Pedersen's sample ends in 2016. Before 2017 the net Sharpe ratio was −0.08, against the benchmark's +0.45. After it, +0.76 against +0.79, over 2,498 periods. So the rule did better after the source than before it, but it still didn't beat the benchmark there: its mean excess was −0.019% a period.

**The thesis is refuted.** It named a net Sharpe ratio at or below +0.26, or at or below 1/N's, as a refutation. The Sharpe ratio is +0.15, below both `time-series-momentum-long-commodities`'s +0.26 and 1/N's +0.26. The drawdown, −51.8%, is shallower than 1/N's −59.0%, but deeper than the 12-month rule's −38.2%. The faster vote didn't exit falls sooner to any profit. From 2011 to 2019 the commodity funds moved sideways and down in swings of a few months. The 1- and 3-month returns turned up on each rebound, so the vote bought each rebound and sold the next dip. That doubled the turnover and gave a long, slow drawdown. The 12-month rule stayed out through most of those swings. The vote did well after 2016, when commodities had longer trends (2021 to 2022, and gold from 2023), but so did holding them.

## What it did without

- **Commodity futures.** Five sector ETFs, which list from 2004 to 2007, stand in for the cross-section of about 24 futures in the sources. So the sample starts in 2005, and the five funds fell together in 2008 and from 2014 to 2015.
- **A full 1/N column before each listing.** The buy-and-hold column holds only GLD until the others list (#1184).
- **A volatility target.** The sources size each market to the same volatility and the whole book to 10% a year. This rule caps each fund at 25% and holds the rest in bills, so its gross exposure was 57% on average.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.76% | +2.83% |
| Sharpe ratio, net | +0.139 | +0.145 |
| Maximum drawdown | -52.3% | -52.3% |
| Costs, of capital | 29.1% | 27.1% |
| Deflated Sharpe ratio | 0.029 | 0.030 |

The verdict does not change.
