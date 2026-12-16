# Euro futures with the speculators at their extremes, weekly

Draw `draw-1216035609`: an explore draw for a weekly strategy in the futures market. Its suggestions put euro FX futures (`6E`) first among the tickers that few strategies use. This thesis was written before any test.

This unit is a revision of `eurusd-speculator-extremes`, and it is trial 2 of that family. That unit read the same CFTC signal once a quarter and traded spot EURUSD. Its write-up said that the rule was coarse: the source finds the effect at the peaks and troughs of positions, and a quarterly rule reads one report in thirteen. This revision changes two things only. It reads every weekly report, and it trades the euro future itself, whose positions the report counts. The signal, the window and the bands stay the same, so that the change in result comes from the horizon and the contract.

## In brief

- **Claim:** Euro futures continue in the direction of the speculators' net position when that position is at an extreme.
- **Rule:** Each week, hold 6E long or short with the speculators when their net share of open interest is more than one standard deviation from its three-year mean, and bills otherwise.
- **Result:** A return of +3.1% a year against bills' +1.8% from 2002 to 2026, with a Sharpe ratio of +0.24 and a drawdown of 14%; rejected.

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

## The result

The harness ran the spec from 8 January 2002 to 15 December 2026, on 6,302 daily bars (`backtests/euro-futures-speculator-extremes-weekly.json`). The first position is in 2004, after 156 reports. This is trial 2 of the family, and the family's first unit was rerun with it.

| | The rule, net | Bills |
| --- | --- | --- |
| Return a year | +3.1% | +1.8% |
| Sharpe ratio | +0.24 | n/a |
| Volatility | 5.9% | 0.1% |
| Max drawdown | -13.6% | 0.0% |

The verdict is **rejected**. The deflated Sharpe ratio is 0.879 over 2 trials, below the level of 0.95. StepM does not reject a zero alpha. The mean excess over bills after costs is positive but small, 0.0058% a day. The book holds 6E 38% of the time. On the days that it holds the future, its mean return is 0.017% a day, and a null of random entries with the same exposure beats it only 0.5% of the time. So the timing has some content over the whole sample. Costs take 18% of its Sharpe ratio before costs, within Carver's limit of a third.

**After the source.** The `after the source` check splits at 31 December 2012, because the spec gives only the year of publication. Before the split, the mean excess over bills is 0.0149% a day, on 2,790 bars. After it, the mean excess is -0.0014% a day, on 3,512 bars. So all of the edge is in the years before the paper was published. After it, the weekly rule earns slightly less than bills.

**Against the family's first trial.** The rerun of `eurusd-speculator-extremes` on the same data gives +3.2% a year, a Sharpe ratio of +0.23 and a drawdown of 25.6%, and it is still rejected (DSR 0.850 over 2 trials). The weekly rule on the future has about the same return and Sharpe ratio, with half the drawdown, because it leaves a position sooner when the extreme passes. After 2012, the quarterly rule's mean excess is +0.0020% a day and the weekly rule's is -0.0014% a day. So the weekly rule does not do better after the source.

**Did the thesis hold?** No. The sign over the whole sample agrees with the continuation reading, not the crowded-trade reading. But the edge does not pass the deflated Sharpe ratio, and it is gone after 2012 at both horizons. Reading every report does not recover the effect after the paper. The write-up of the first trial thought that the quarterly rule missed short peaks. This trial shows that a short peak does not explain the weak result after 2012.

## What it did without

- The paper's full text and its sample end. Only the RePEc abstract was read, in the first trial. #1800 reviews the paper.
- A back-adjusted contract with a stated roll. Yahoo's front month is back-adjusted by the harness at each roll, from the registry's last trading day. The harness flags 11 bars of 6E above four standard deviations as possible bad ticks.
- A cross-section. The CFTC dataset here has one currency future, 6E, so the rule can't compare positions across currencies, as the paper does.
- The categories of the TFF report. The rule keeps the legacy non-commercials, so that it differs from the first trial only in horizon and contract. The TFF report's leveraged funds and asset managers are known only from December 2010, which would leave about 13 years after a three-year window.

## Datasets that would make it better

- The CFTC's reports for the other CME currency futures (6J, 6B, 6A, 6C, 6S, 6N), from the same free API. They would give a cross-section of seven pairs. They are recorded under `wanted`.

## Literature issues opened

None. Tornell and Yuan (2012) already has #1800. This run was unattended, so it read no other source.
