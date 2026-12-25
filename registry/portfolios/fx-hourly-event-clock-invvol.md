# Four hourly currency rules timed by events, under inverse-volatility weights

Draw `draw-1216155739`: an explore draw for an hourly portfolio in the fx market. This thesis was written before any test.

The draw suggested `fomc-week-dollar-short`, `football-winter-break-form`, `gold-real-value-zscore`, `polymarket-btc-daily-news-surge-favourites` and `time-series-momentum-long-commodities-vol-target`, with `inverse_volatility` weighting. The portfolio keeps the suggested weighting. It doesn't hold the suggested strategies:

- `fomc-week-dollar-short` is the only suggestion in fx, and it is weekly. It holds for a week, so it would not share the book by the hour.
- The other four are not in fx: football, gold, a Polymarket contract and commodity ETFs.

No portfolio in the registry holds hourly currency rules yet. The draw's note says that no fx ticker has a long hourly source, so each member reads about 730 days of Yahoo's hourly bars (#1360). That is too few to judge one sparse rule, and this portfolio is partly a way to pool several of them.

## In brief

- **Claim:** Four sparse hourly currency rules, each timed by one kind of event, give a book whose Sharpe ratio over bills is above the best member's.
- **Rule:** Hold `fomc-dollar-expected-move`, `cad-follows-crude-eia-reaction`, `usdjpy-gotobi-tokyo-fix` and `aud-nzd-sydney-hours-follow`, weighted by inverse volatility over 120 hourly bars.
- **Result:** Return −3.3% a year against bills' +1.8% from 2003 to 2026, Sharpe −1.48, with a drawdown of 56.6%; rejected.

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

Under inverse-volatility weights, a member that holds only bills now has zero spread and gets weight 0 (`registry/README.md`, *Portfolios*; `portfolio_weights.book_returns`). (Corrected on 2026-12-16 after the test: the first text said "held only bills in the window". The harness reads each member's holdings now, applied to the window's closes. The rule did not change.) So when only one member holds a pair, that member takes the book. The weights act as a clock that passes the whole bankroll from one event to the next. When two members hold pairs in one window, the weights split the book by their spread. The book then holds a pair for the sum of the members' hours, so it collects each member's excess over bills. If each member's excess in its own hours is above zero, the means add while the spreads add in quadrature, and the book's Sharpe ratio rises above each member's.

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

## The test

`scripts/backtest_portfolios.py --only fx-hourly-event-clock-invvol` ran the portfolio on the store's hourly bars from 2024-02-15 to 2026-12-16, 17,612 hourly periods. Each member's hourly series was copied into the portfolio store from the member's own cache. The record is `backtests/portfolios/fx-hourly-event-clock-invvol.json`.

| | Return a year | Sharpe over bills | Drawdown |
| --- | --- | --- | --- |
| The book | −2.1% | −2.36 | 8.0% |
| Bills | +4.4% | | |
| Buy and hold (the members' pairs) | +1.7% | −0.23 | 13.3% |
| Best member, `cad-follows-crude-eia-reaction` (its own record) | +3.7% | −0.43 | 0.6% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.000 over 1 trial, StepM does not reject a zero alpha, and the excess over bills after costs and tax is below zero.

## Did the thesis hold?

No. The book's Sharpe ratio over bills, −2.36, is far below the best member's, −0.43. The refutation that the thesis set has happened.

The clock worked as the mechanism said. The book held a pair for 12.8% of the hours, close to the sum of the members' 14%. Its costs came to 16.8% of capital, close to the sum of the members' 17%. So the book did collect each member's hours at full size. But each member's excess over bills in its own hours was below zero after costs, so the excesses added to a larger loss. The members' excess a year sums to about −6.4%, and the book's excess was −6.5% (−2.1% against bills' +4.4%). The spread rose less than the loss, so the Sharpe ratio fell. Pooling does not make a rule with a negative edge pay. It only makes the loss easier to see.

The contributions to the book's mean hourly return were +0.3 and +1.7 millionths for the FOMC and EIA members, and −1.6 and −1.1 millionths for the gotobi and Sydney members.

The spec sets no `source`, so the record has no check after a source's date.

## What it had to do without

- Each member reads about 730 days of Yahoo's hourly bars, the limit that the draw's note gives (#1360). The sample has about 23 FOMC statements, 150 EIA reports and 200 gotobi days.
- The members were chosen with their results known (*The members*). A good result would have been weak evidence. A bad one is not weakened by it.
- Costs are the harness's estimates for each pair, not quoted spreads at each fill.

## Datasets that would help

Hourly bars of the dollar pairs from 2003, built from Dukascopy's free tick data, would give each member about twenty years of events in place of 730 days. `aud-nzd-sydney-hours-short` already asks for that dataset under `wanted`, so this spec adds none.

## Literature

The members' sources already have open literature issues: Karnaukh (2018), #2325; Ito and Yamada, #1876; Breedon and Ranaldo (2013), #1176. The portfolio adds no new source, so no issue was opened.

## Rerun on Dukascopy's history from 2003 (2026-12-18, #3287)

Its currency-pair members now read Dukascopy's hourly mid bars (`dukascopy`), not Yahoo's. The test spans 2003-05-04 to 2026-12-18, 147,805 hourly periods. Yahoo's history started on 2024-02-15.

| | Yahoo, from 2024 | Dukascopy, from 2003 |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -2.1% | -8.2% |
| Sharpe ratio, net | -2.36 | -5.14 |
| Maximum drawdown | -8.0% | -86.8% |
| Costs, of capital | 16.8% | 111.3% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The longer test agrees with the short one. Each member loses after costs over 23 years, and inverse-volatility weights do not change that.

## Rerun at the quoted spread (2026-12-20, #3296)

A fill on these pairs now pays the bar's own quoted spread, or the registry's minimum when that is wider (`open_familyoffice/costs/quotes.py`). Before, a fill before 2024 paid an estimate from the bars' ranges, which is mostly volatility. Both runs use the same bars, 2003-05-04 to 2026-12-18, 147,805 hourly periods.

| | Estimated spread before 2024 | Quoted spread |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -8.2% | -4.3% |
| Sharpe ratio, net | -5.14 | -3.20 |
| Maximum drawdown | -86.8% | -64.9% |
| Costs, of capital | 111.3% | 94.4% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The costs are lower at the quoted spread, but the verdict does not change. So the high estimate was not the cause of the rejection.

## Rerun with uncapped fills (2026-12-23, #3910)

The harness cut each fill on a Dukascopy bar to 10% of the bank's own volume, read as units of the currency. So a position was built in slices over many hours, and each slice paid the minimum commission. A bank's own volume isn't the market's, so it no longer caps a fill (`open_familyoffice/costs/quotes.py`). Both runs use the same bars and the same rules.

| | Capped fills | Uncapped fills |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | -4.3% | -3.3% |
| Sharpe ratio, net | -3.20 | -1.48 |
| Maximum drawdown | -64.9% | -56.6% |
| Costs, of capital | 94.4% | 103.3% |
| Mean gross exposure | 4.5% | 9.5% |
| Deflated Sharpe ratio | 0.00 | 0.00 |

The verdict does not change.
