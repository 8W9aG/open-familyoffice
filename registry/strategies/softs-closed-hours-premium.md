# Coffee and cocoa futures held while their exchange is shut

Draw `draw-1217210222`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `CT` and `KC`. This unit uses `KC` from that list, and adds `CC`, which has the same trading hours. This thesis is committed before any test.

## In brief

- **Claim:** Coffee and cocoa futures earn a premium while ICE is shut, so a long position over the daily closure beats bills.
- **Rule:** Hold KC and CC long in equal shares from the 13:00 close to the close of the next session's first hourly bar, else bills.
- **Result:** Return −99.3% a year against bills' +4.2% from 2024 to 2026, Sharpe −13.62, with a drawdown of 100%; rejected.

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

## The test

`uv run python scripts/backtest.py softs-closed-hours-premium`, on Yahoo's hourly bars of `KC=F` and `CC=F` from 2024-07-22 to 2026-12-17, with the harness's range-estimated spreads, IBKR's fees and UK tax. There were two runs, so the ledger has two trials of this rule.

**Trial 1, `from: 12.75`, as the thesis gave it.** It held only over weekends. Yahoo gives the 13:00 bar of both futures a volume of 0 on almost every Monday to Thursday: 473 of 480 such bars for `KC`, and 475 of 481 for `CC`. Fridays' 13:00 bars have volume. The harness fills nothing in a bar of volume 0 (#2646). So the order at 13:00 traded only on Fridays. That run held 129 periods, with a return of −30.2% a year, a Sharpe ratio of −2.07 and a drawdown of 65%; rejected. It was not the test that the thesis asked for.

**Trial 2, `from: 11.75`, the recorded run.** The gate now opens at the 12:00 bar. So the order fills at that bar's close, at 13:00, and the position is held through the 13:00 bar and the closure to the close of the next session's first bar. This adds the session's last half hour to the hold, and it is the only change. It held 1,209 periods.

## The result

**Rejected.** From `backtests/softs-closed-hours-premium.json`: a return of −98.3% a year against bills' +4.2%, a Sharpe ratio of −12.27 and a drawdown of 100%. The deflated Sharpe ratio is 0.000, StepM doesn't reject zero, and the excess after costs and tax is below zero. The unit sets no `source`, so the after-source check doesn't apply.

**The thesis did not hold, also before costs.** From the same Yahoo bars, the hold from the 12:00 bar's close to the next session's first close earned −0.75 bp a night in equal shares of the two futures, with `t` −0.14 over 579 nights. Moves over 12% were left out, to drop roll jumps. The Friday holds, over the weekend, earned +8.6 bp, with `t` +0.60 over 110 weekends, which isn't evidence. So there is no premium for the closure in this sample. Costs then took the rest. The range estimate of the spread of an hourly bar of these futures is large: the median hourly bar's high is 1.0% over its low for `KC` and 1.5% for `CC`. So the held periods lost 0.42% each on average after costs.

**The two futures split their return in opposite ways, and that looks like the data.** Before costs, `KC` lost 42 bp a night from 13:00 to 05:00 (`t` −4.95) and made 40 bp in the session (`t` +3.73). `CC` made 39 bp a night (`t` +4.08) and lost 41 bp in the session (`t` −2.91). In each future, most of the night move comes in two bars: the 13:00 bar of volume 0 (`KC` −22 bp, `CC` +16 bp on average) and the first bar of the next session. Then the session's first hours reverse it. A real premium would not change sign between two softs with the same hours, at a `t` near 4 each. The more likely cause is the way that Yahoo's continuous hourly series prices the bar after the close of trading, such as a settlement price or another contract's price. This run can't tell which. So the night and day split of these series should not be trusted until it is checked against single contracts.

## What it had to do without

- **Long hourly bars of single contracts.** Yahoo keeps about 730 days of a continuous front-month series, with roll jumps, and with a last bar of the day that has no volume on most weekdays. That bar decided trial 1 and may decide the night return.
- **A quoted spread.** `KC` and `CC` have no `spread` in `registry/tickers/`, so each trade pays a spread estimated from hourly ranges, which is mostly volatility (#1175). A one-tick spread is about 0.02% for `KC` and 0.01% to 0.02% for `CC`, much less than the estimate. But the gross return was not above 0, so a lower cost would not save the rule.
- The wanted dataset is in the YAML: single ICE contracts with quotes, from a paid source.

## Literature

No literature issue was opened. The only paper that the thesis cites, Lou, Polk and Skouras (2019), already has its page in `docs/literature/`. This run was unattended and read no external source.
