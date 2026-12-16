# Four hourly currency rules timed by events, under inverse-volatility weights

Draw `draw-1216155739`: an explore draw for an hourly portfolio in the fx market. This thesis was written before any test.

The draw suggested `fomc-week-dollar-short`, `football-winter-break-form`, `gold-real-value-zscore`, `polymarket-btc-daily-news-surge-favourites` and `time-series-momentum-long-commodities-vol-target`, with `inverse_volatility` weighting. The portfolio keeps the suggested weighting. It doesn't hold the suggested strategies:

- `fomc-week-dollar-short` is the only suggestion in fx, and it is weekly. It holds for a week, so it would not share the book by the hour.
- The other four are not in fx: football, gold, a Polymarket contract and commodity ETFs.

No portfolio in the registry holds hourly currency rules yet. The draw's note says that no fx ticker has a long hourly source, so each member reads about 730 days of Yahoo's hourly bars (#1360). That is too few to judge one sparse rule, and this portfolio is partly a way to pool several of them.

## The claim

Four hourly currency rules, each of which holds a pair only around one kind of event and holds bills otherwise, give a book whose Sharpe ratio over bills is above that of the best of the four alone.

## The members

The registry has 18 hourly rules in fx (the dollar pairs and the euro future 6E). All 18 are rejected. The portfolio holds one rule for each of four events that do not share hours. Each holds for at most 6% of the hours, and the costs of each over the whole run came to at most 7% of its capital:

| Member | Event | Holds | Source |
| --- | --- | --- | --- |
| `fomc-dollar-expected-move` | each scheduled FOMC statement | EURUSD and GBPUSD for the 48 hours before it, on the side of the rate change that the Treasury market expects | Karnaukh (2018) |
| `cad-follows-crude-eia-reaction` | each weekly EIA crude report | CADUSD from 12:00 to 16:00 New York time, on the side of crude's move over the release | the rule's own |
| `usdjpy-gotobi-tokyo-fix` | each gotobi day and month end | USDJPY long from 09:00 to 10:00 Tokyo time | Ito and Yamada (2016) |
| `aud-nzd-sydney-hours-follow` | an overnight fall of more than one standard deviation | AUDUSD or NZDUSD short from 09:00 to 17:00 Sydney time | Breedon and Ranaldo (2013) |

The members were chosen with their published results known: these are four of the five hourly fx rules whose return a year was above zero, and their costs were low. That choice is a selection on the members' own results, so a good book here is weaker evidence than its numbers say. The other 13 hourly fx rules lost money. The fifth rule that made money, `fomc-eurusd-dollar-short`, holds EURUSD in the same hours as the FOMC member, so the portfolio holds only the FOMC rule with the higher Sharpe ratio.

## The mechanism

Each member holds a pair for a few hours around a scheduled event, where a known group of traders must trade: the dollar buyers at the Tokyo fix, traders who move the euro and the pound on the expected rate change before the Fed's statement, and Canadian dollar traders who follow crude's reaction to the EIA report. In the other hours each member holds bills. So each member alone holds a pair for between 1% and 6% of the hours, and its return a year is close to the bill rate. Its Sharpe ratio over bills is then a small mean over a small spread, from too few events in 730 days to tell from zero.

Under inverse-volatility weights, a member that held only bills in the window has zero spread and gets weight 0 (`registry/README.md`, *Portfolios*). So when only one member holds a pair, that member takes the book. The weights act as a clock that passes the whole bankroll from one event to the next. When two members hold pairs in one window, the weights split the book by their spread. The book then holds a pair for the sum of the members' hours, so it collects each member's excess over bills. If each member's excess in its own hours is above zero, the means add while the spreads add in quadrature, and the book's Sharpe ratio rises above each member's.

The traders who lose are those who must trade at a fix, or who trade on the event without regard to price.

## The sources

- Karnaukh (2018), for the FOMC member. The member's thesis gives the source's dates.
- Ito and Yamada (2016), for the gotobi member.
- Breedon and Ranaldo (2013), for the Sydney-hours member.
- The portfolio's claim, that sparse rules pooled by a clock weighting add their excess, is this unit's own. It has no source, so the spec sets no `source` and the backtest has no split after a source.

## What the dependency graph says

The latest build has no usable edge into `CADUSD` (`docs/tickers/CADUSD.md`, section 4). No member rests on an edge from the graph, and the portfolio uses none.

## The exact rule

- Members: `fomc-dollar-expected-move`, `cad-follows-crude-eia-reaction`, `usdjpy-gotobi-tokyo-fix` and `aud-nzd-sydney-hours-follow`, each run as registered.
- Weighting: `inverse_volatility` over each member's last 120 hourly book returns (`window: 120`), set again each hour. 120 bars is one week of a currency market's 24 hours on 5 days. It was chosen from the calendar, not tuned.
- The benchmark is bills, as for each member.

## The result expected, and what would refute it

Expected: each member's return a year was 1.9% to 3.7%, against bills' 4.2% to 4.4%, so each member's excess over bills was below zero after costs. If the book only adds the members' excess, it also loses to bills. The claim holds only if pooling the hours lifts the Sharpe ratio over bills above the best member's (`cad-follows-crude-eia-reaction`, −0.43).

Refuted if the book's Sharpe ratio over bills is at or below −0.43, the best member's. The verdict label comes from the harness.
