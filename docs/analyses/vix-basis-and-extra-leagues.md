# Two more unrelated sources: the VIX futures basis and 16 extra football leagues (2026-12-27)

The best portfolio so far, P8 of `closed-end-fund-discounts.md`, has a Sharpe ratio of +1.87 on monthly returns out of sample. One more unrelated source at about +0.7 would bring it to the goal of 2.0. This page was committed before any return below was computed.

## V1: the VIX futures basis, hedged

Simon and Campasano ("The VIX Futures Basis: Evidence and Trading Strategies", 2014) sell VIX futures when the curve is in contango and buy them when it is inverted. The rule below follows Quantpedia's summary, because the paper's own page refused the request. The summary puts the paper's sample end in 2011.

- **Contract:** the nearest monthly VIX future with at least ten business days to its settlement, from Cboe's free daily files.
- **Signal:** the daily roll is the future's settlement price less the VIX, over the business days to settlement. Sell when it is above +0.10 points, and buy when it is below -0.10.
- **Holding:** five sessions. Then the rule reads the signal again.
- **Hedge:** S&P 500 exposure through SPY's returns. The ratio comes from a regression of the future's daily change on the index's return, alone and times the days to settlement. It reads all sessions before the decision, 252 or more, and is set at entry.
- **Timing:** the signal reads one session's settlement, and the trade fills at the next session's settlement.
- **Costs:** 0.05 points a side on the future and 1 bp a side on the hedge. Double costs are the stress. When a trade follows another in the same contract and direction, the future is still charged in full.
- **Size:** futures worth the whole capital at entry. The portfolio model then scales it to its own volatility target, and charges its full size to the budget.
- **Out of sample:** from January 2015, the year after publication.

## H4: the odds-dispersion rule on 16 extra leagues

football-data.co.uk also has one file for each of 16 other countries, from 2012. No rule in this search has read them.

- **Rule:** the live rule's consensus and margin, `1 / Avg` less 0.05, and 1% of the bankroll a bet.
- **Prices:** these files hold closing prices only. The named bookmakers are Pinnacle, until 23 July 2025, and bet365. Betfair's exchange is left out, because its commission differs by customer.
- **Runs:** one, on all 16 leagues together. No league is dropped after the result.

## The portfolio test

**P9** is P8 with V1 and H4 as members, if each passes. A source passes when its return out of sample is above 0 by two standard errors, and its monthly Sharpe ratio there is +0.4 or more. If only one passes, P9 has only that one.

## What would refute it

The goal fails when P9 is under 2.0 on monthly returns from 2018. Both tests count as trials of this search, whatever they show.

## Result

Each test ran once on 27 December 2026. Both fail, so P9 is not built, and the best portfolio stays P8 at +1.87.

| V1, monthly Sharpe ratio | 2007 to 2014 | From 2015 | From 2018 | From July 2021 |
| --- | --- | --- | --- | --- |
| With costs | +1.28 | -0.38 (t = -1.3) | -0.44 | -0.89 |
| No costs | +1.59 | +0.03 | -0.09 | -0.46 |
| Double costs | +0.95 | -0.79 | -0.78 | -1.32 |

- **V1 worked until the paper was published, then stopped.** Before costs it has earned nothing since 2015.
- **A gap in the data:** 112 sessions in 2012 and 2013 have no contract, because the free files for 2013 start in that January. They are before the years that decide the test.

| H4 | Bets | Return per unit staked | Standard error |
| --- | --- | --- | --- |
| All 16 leagues, from 2012 | 294 | -1.2% | 8.5% |
| From 2018 | 42 | -30.5% | 19.1% |

- **H4 rarely finds a bet.** Nearly all of its bets are at Pinnacle, whose closing price is seldom far above the average. The files name few other bookmakers. So H4 says little about the live rule, which reads pre-match prices from more bookmakers.
