# Commodity ETFs held while the 12-month and 3-month trends agree

## What failed in `time-series-momentum-commodities-vote`

`time-series-momentum-commodities-vote` held each of GLD, SLV, DBA, DBB and DBE when two or more of its 1-, 3- and 12-month returns were above zero. Its net Sharpe ratio was +0.15, against +0.50 for buy and hold and +0.26 for the 12-month rule, `time-series-momentum-long-commodities`. Its drawdown was −51.8%. It is rejected. Two things failed:

- **The vote bought rebounds in downtrends.** From 2011 to 2019 the funds fell in swings of a few months. On each rebound the 1- and 3-month returns turned up, and two votes of three were enough to buy, while the 12-month return was still below zero. The next dip sold the position. So the rule paid costs on each swing and lost on most of them.
- **The 1-month return is noise at this horizon.** It doubled the turnover, to 1.73% a rebalance, against 0.83% for the 12-month rule.

The 12-month rule had the other fault: it turns late, and it exits only a year into a fall.

## The claim

In commodity ETFs, a long position that needs both the 12-month and the 3-month trend to be up times the assets better than the 2-of-3 vote and the 12-month rule alone. Its net Sharpe ratio is above both, and above buy and hold of the five.

## The mechanism

Commodity prices trend because supply responds slowly: a mine, a harvest or a refinery takes months to change output, so a shortage or a glut lasts (Hurst, Ooi and Pedersen 2017; Moskowitz, Ooi and Pedersen 2012). A long-only book that holds a commodity in its uptrend, and bills in its downtrend, earns part of that move. The holders who stay through a long fall lose to it.

The two conditions do two different tasks:

- **The 12-month return is the gate.** It stops the rule from buying a rebound inside a long fall, which was the vote's main loss.
- **The 3-month return is the exit.** Inside a long rise, it moves the asset to bills a few months after a top, not a year after it, which was the 12-month rule's fault.

The 1-month return is dropped, because it caused most of the vote's turnover.

## The sources

- Hurst, Ooi and Pedersen (2017), reviewed in `docs/literature/century-of-trend-following.md`. Its sample ends in 2016, and it was published in 2017. It mixes 1-, 3- and 12-month trends in each market, commodities among them.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`.
- Gorton and Rouwenhorst (2006), reviewed in `docs/literature/commodity-futures-facts.md`: a long-only commodity index earned little in the decade after it was published. So a long-only trend rule can add value in commodities.
- `time-series-momentum-commodities-vote` and `time-series-momentum-long-commodities`, whose results are above.

## What the dependency graph says

Only GLD has a report, `docs/tickers/GLD.md`, with `data_through: 2026-12-10`. Its section 4 says that the latest build has no usable edge into GLD. SLV, DBA, DBB and DBE have no report. The rule uses each asset's own past prices, and uses no edge of the graph.

## The exact rule

At the start of each month, for each of GLD, SLV, DBA, DBB and DBE:

- Take its returns over the last 63 and 252 weekday bars.
- Hold it long when both returns are above zero.

Weight the assets that are held inverse to their volatility over the last 63 weekday bars, and cap each at 25%. The rest of the book earns three-month bill interest. The universe, the volatility window, the cap and the benchmark are those of `time-series-momentum-commodities-vote`, so the entry and exit condition is the only change. `family: time-series-momentum`. The benchmark is buy and hold of the five, with 1/N.

Parameters: `medium: 63`, `slow: 252`, `vol_window: 63`, `zero: 0`, `max_weight: 0.25`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above `time-series-momentum-commodities-vote`'s +0.15 and `time-series-momentum-long-commodities`'s +0.26, and above the buy-and-hold benchmark's, with a drawdown shallower than −38.2%. Turnover below the vote's 1.73% a rebalance.

Refuted if the net Sharpe ratio is at or below +0.26, or at or below the benchmark's. A Sharpe ratio above +0.26 but at or below the benchmark's means that the gate repairs the vote, but that the rule still doesn't beat holding the funds.
