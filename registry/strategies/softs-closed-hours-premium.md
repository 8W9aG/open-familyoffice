# Coffee and cocoa futures held while their exchange is shut

Draw `draw-1217210222`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `CT` and `KC`. This unit uses `KC` from that list, and adds `CC`, which has the same trading hours. This thesis is committed before any test.

## The claim

ICE coffee (`KC`) and cocoa (`CC`) futures earn their return while ICE Futures U.S. is shut, not while it trades. A long position held from the session's last hourly close (13:30 New York time) to the close of the next session's first hourly bar (05:00 New York time) beats bills after costs. The same two futures held in the trading session earn less per hour than they earn while the market is shut.

## The mechanism

ICE trades coffee from 04:15 to 13:30 and cocoa from 04:45 to 13:30, New York time. So each weekday the market is shut for about 15 hours, and from Friday to Monday for about 63 hours. In that time, the news that moves these crops still comes: the weather in Brazil, Vietnam, Côte d'Ivoire and Ghana, and the Brazilian real, which trades to 17:00. A holder can't hedge or exit then. A long holder who carries that risk should be paid for it, as a premium for a position that no one can close. Short hedgers, such as producers and exporters who sell forward, want their hedge to stay on over the closure. Speculators who take the other side only in the session, and close before the end, pay a part of the premium away. The losers are the session-only traders, and the short hedgers who pay to hold their hedge over the night.

This is a weak mechanism. No source that this thesis cites tested it on softs.

## The sources

- Lou, D., Polk, C. and Skouras, S. (2019). A tug of war: Overnight versus intraday expected returns (`docs/literature/overnight-intraday-tug-of-war.md`). On US stocks from 1993 to 2013, the market's whole return came overnight, and the paper warns that a daily round trip costs more than it earns. It did not test futures or softs. So this unit sets no `source`, and its after-source check doesn't apply: the paper's sample ended in 2013, before all of this unit's data.
- `precious-metals-overnight-gc` and `precious-metals-overnight-mgc` (this registry): COMEX gold's night bars beat its US-day bars before costs, but the range-estimated spread took all of the gain in `GC`. `KC` and `CC` have no quoted spread in `registry/tickers/`, so the same may happen here.

No new source was read. This run is unattended, so it read no external page.

## What the dependency graph says

Neither `KC` nor `CC` has a research report in `docs/tickers/`. In `registry/graphs/suggested-edges.json` (the build as of 2020-01-01), `EWZ`, `EEM` and `EZA` each predict `KC=F` at a lag of 1 day with a positive sign. `DBA` predicts `CC=F` at a lag of 1 day with a positive sign. These funds close at 16:00 New York time, after the softs close at 13:30. So the edges agree that news after the softs' close moves them at the next open. They say nothing about the sign of the mean move across the closure. The rule uses none of these edges.

## The exact rule

- **Tickers:** `KC` and `CC`, in equal shares, long only.
- **When:** the rule acts at the bar that starts at 13:00 New York time, the session's last hourly bar. The gate is `clock(America/New_York) >= 12.75 and < 13.75`. The order fills at that bar's close, about 13:30. The position is held to the close of the next bar, the first bar of the next session, about 05:00. So each weekday it holds the closure and the first half hour of trading. On a Friday, it holds over the weekend.
- **Else:** bills (DTB3), which are also the benchmark.
- **Parameters:** `from: 12.75` and `to: 13.75`, set from the session's hours, not tuned. This is the only trial.
- **Costs:** the harness's, with each future's spread estimated from its hourly ranges (#1175), a round trip a day.

## The result expected, and what refutes it

- **Expected:** a mean held return above bills before costs, and a Sharpe ratio above 0 after costs, with each held bar earning more than the mean session bar.
- **Refuted** if the net Sharpe ratio is not above 0, or if the held bars earn no more on average than the session's bars before costs. The deflated Sharpe ratio on about two years of Yahoo's hourly bars will very likely fail. A pass of the other checks is then a reason to get longer data, not a result.
