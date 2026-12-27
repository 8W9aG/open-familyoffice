# Commodity ETFs held while the 12-month and 3-month trends agree

## In brief

- **Claim:** In commodity ETFs, a long position that needs both the 12-month and 3-month trends up beats the 2-of-3 trend vote, the 12-month rule and holding the funds.
- **Rule:** Each month, hold each of GLD, SLV, DBA, DBB and DBE long when its 63- and 252-day returns are both positive, weighted by inverse volatility with a 25% cap, else bills.
- **Result:** Sharpe +0.22 against buy and hold's +0.30 from 2005 to 2026, with a drawdown of 34% against 55%; rejected.

## What failed in `time-series-momentum-commodities-vote`

`time-series-momentum-commodities-vote` held each of GLD, SLV, DBA, DBB and DBE when two or more of its 1-, 3- and 12-month returns were above zero. In its write-up, its net Sharpe ratio was +0.15, against +0.50 for buy and hold, which then held only GLD until the others listed, and +0.26 for the 12-month rule, `time-series-momentum-long-commodities`. Its drawdown was −51.8%. It is rejected. Two things failed:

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

## The result

The test: `uv run python scripts/backtest.py time-series-momentum-commodities-gated --family`, on Yahoo's prices from 2005-12-02 to 2026-12-17 (5,293 periods), with idle cash at the three-month bill rate and UK tax. The run also scored the family's other 31 members again, so that each record counts the family's 32 trials.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.110 against the level 0.95, over the family's 32 trials. StepM doesn't reject a zero alpha. The mean excess over the benchmark after costs and tax is −0.000215 a period.

| Metric | This trial, net | Buy and hold (each fund from its listing, #1422) | 1/N, from each listing |
| --- | --- | --- | --- |
| Total | +111.0% | +222.0% | |
| A year | +3.6% | +5.7% | +4.8% |
| Volatility | 10.1% | 17.7% | |
| Sharpe ratio | +0.22 | +0.31 | +0.25 |
| Max drawdown | −33.5% | −55.2% | −59.0% |

On the same data, `time-series-momentum-commodities-vote` had a net Sharpe ratio of +0.15 and a drawdown of −51.8%. `time-series-momentum-long-commodities`, the 12-month rule, had +0.25 and −38.2%.

Time in market was 75.8% and the mean gross exposure was 40.2%. Costs came to 20.4% of capital, 15% of the Sharpe ratio before costs, within Carver's limit of a third. Turnover was 1.19% a rebalance: less than the vote's 1.73%, but more than the 12-month rule's 0.83%. Capital efficiency was 0.057. The in-market return was +0.013% a period, against +0.028% for the benchmark, so the rule doesn't qualify for the shared pool (null p 0.44).

**After the source.** Hurst, Ooi and Pedersen's sample ends in 2016. Before 2017 the net Sharpe ratio was +0.13, against the benchmark's +0.21. After it, +0.66 against +0.68, over 2,504 periods. So the rule didn't beat the benchmark after the source, and its mean excess there was −0.014% a period.

**The thesis is refuted.** It named a net Sharpe ratio at or below +0.26, or at or below the benchmark's, as a refutation. The Sharpe ratio is +0.22, below the benchmark's +0.31 and the 12-month rule's +0.25.

The gate did part of what the thesis said. It repaired most of the vote's loss: the Sharpe ratio went from +0.15 to +0.22, the drawdown from −51.8% to −33.5%, and the turnover fell by a third. The drawdown is also the shallowest of the three commodity trend rules. But the 3-month exit didn't add to the 12-month rule. It sold each fund on a dip of a few months inside a rise, and bought it back only when the 3-month return turned up again. So the rule held 40% of capital on average, and missed part of each rise. In these five funds, the trends that a 3-month return finds are too short to pay for the trades.

## What it did without

- **Commodity futures.** Five sector ETFs, which list from 2004 to 2007, stand in for the cross-section of about 24 futures in the sources. So the sample starts in 2005, and the five funds fell together in 2008 and from 2014 to 2015.
- **A volatility target.** The sources size each market to the same volatility and the whole book to 10% a year. This rule caps each fund at 25% and holds the rest in bills, so its gross exposure was 40% on average.

## Literature issues opened

None. Its sources are reviewed already in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `DBA`, `DBB` and `DBE`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 they now pay 4 bp (`DBA`), 5 bp (`DBB`), 24 bp (`DBE`). Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar. The earlier run is of 2026-12-19, before the harness charged price impact (#3492). So the difference also holds that and other later changes to the harness.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +3.51% | +3.60% |
| Sharpe ratio, net | +0.215 | +0.223 |
| Maximum drawdown | -33.8% | -33.8% |
| Costs, of capital | 23.3% | 20.1% |
| Deflated Sharpe ratio | 0.061 | 0.065 |

The verdict does not change.
