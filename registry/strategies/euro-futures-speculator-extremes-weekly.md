# Euro futures with the speculators at their extremes, weekly

Draw `draw-1216035609`: an explore draw for a weekly strategy in the futures market. Its suggestions put euro FX futures (`6E`) first among the tickers that few strategies use. This thesis was written before any test.

This unit is a revision of `eurusd-speculator-extremes`, and it is trial 2 of that family. That unit read the same CFTC signal once a quarter and traded spot EURUSD. Its write-up said that the rule was coarse: the source finds the effect at the peaks and troughs of positions, and a quarterly rule reads one report in thirteen. This revision changes two things only. It reads every weekly report, and it trades the euro future itself, whose positions the report counts. The signal, the window and the bands stay the same, so that the change in result comes from the horizon and the contract.

## The claim

When the large speculators in euro futures hold an unusually large net long position, the euro future rises over the next week. When they hold an unusually large net short position, it falls. So each week, after the latest report is released, hold 6E long when the speculators' net position, as a share of open interest, is more than one standard deviation above its mean over the last three years. Hold it short when that share is more than one standard deviation below. Hold bills otherwise. The book earns more than bills, after costs.

## The mechanism

Large speculators in currency futures are mostly trend-followers and macro funds. Their positions build over weeks, as they add to a view, and the flows behind that view continue in the spot market. An extreme position marks a view that is held widely and that is still being expressed. So the price continues in the direction of the position. The ones who lose are the commercial hedgers on the other side, who pay for the insurance that they buy, and traders who go against the trend too early.

A weekly rule acts on a peak within days of the report, and it leaves the position when the peak passes. A quarterly rule can hold a position for up to three months after the view has unwound. If the effect is real but short, the weekly rule sees it and the quarterly rule does not.

The risk is the opposite reading: an extreme position is a crowded trade, and a crowded trade reverses when it unwinds. The sign of the result separates the two readings.

## The sources

- Tornell and Yuan (2012), "Speculation and hedging in the currency futures markets: Are they informative to the spot exchange rates", *Journal of Futures Markets* 32(2), pp. 122–151. The family's first write-up read its abstract on RePEc: the peaks and troughs of net positions are in general useful predictors of major spot exchange rates, speculative positions tend to forecast continuations, and hedging positions tend to forecast reversals. Its sample end is not known here. The abstract gives the year of publication, 2012, and not a day. So the spec gives `published: 2012`, and the `after the source` check splits at the end of that year. #1800 reviews the paper.
- No page in `docs/literature/` covers the CFTC's positions or this paper. This run is unattended, so no other source was read.

## What the dependency graph says

The draw suggests one graph edge on this ticker, from the build as of 2020-01-01: `yahoo-finance/EURUSD=X -> yahoo-finance/6E=F`, lag 1, sign +1. That edge is most likely a matter of close times: Yahoo stamps the spot rate's daily bar earlier than the future's settlement, so the spot rate leads the future by part of a day. It says nothing about speculators' positions. This thesis uses no graph edge, and it neither agrees nor disagrees with that one.

## The exact rule

- Ticker: `6E`, Yahoo's continuous front month of CME euro FX futures, back-adjusted by ratio at each roll (the ticker's registry entry).
- Signal series: `cftc-cot` symbol `legacy.6E`, the CFTC's legacy report of euro FX futures. The signal is the non-commercials' net position (`noncomm_net`) divided by open interest (`open_interest`). Each report is read only from its release, usually on Friday at 15:30 ET.
- Score: the z-score of that share over the last `history: 156` reports, about three years.
- Gate: the future is held only when the z-score is above `band: 1` or below `minus_band: -1`. These are the family's values. They were not tuned, and this revision does not change them.
- Sizing: `side: sign`. Hold 6E long when the z-score is above 1, and short when it is below -1. The rest of the time, hold bills.
- Horizon: weekly. The rule reads the latest released report at each weekly rebalance.
- Benchmark: cash (three-month bills), because the book holds bills when there is no extreme position.

## The result expected, and what refutes it

Expected: a small positive excess return over bills, larger a year than the quarterly rule's, because the weekly rule acts on each peak sooner.

Refuted if the net mean excess over bills is at or below 0, or if the deflated Sharpe ratio, counted over both trials of the family, is below the harness's level. A clearly negative excess would support the crowded-trade reading. Also refuted, as a revision, if the weekly rule does no better than the quarterly rule after 2012, where the family's first trial found almost no edge.
