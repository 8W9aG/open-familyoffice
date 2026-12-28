# The hour before the month-end London fix, on the equity hedgers' side

## The claim

When US equities beat foreign equities over a month, the euro and the pound rise against the dollar in the hour before the London 4 p.m. fix on the month's last weekday. When US equities lag, they fall. So a position in EURUSD and GBPUSD on the side of the month's relative equity return, held only from 15:00 to 16:00 London time on that day, earns more than its two fills cost, and more than bills.

## What failed before, and what this revision changes

It is a `revise` draw (`draw-1228160731`) on hourly `fx`, on `usd-fix-reversal-month-end`. It is the fifth trial in the family of `usd-european-fix-reversal` (#1217). The four earlier members are all rejected:

- `usd-european-fix-reversal` and `usd-fix-reversal-euro-pound` hold a fixed side in two windows on every weekday. The costs of four fills a day took all their capital.
- `usd-fix-reversal-month-end`, the unit that this draw revises, holds the same windows and sides on the month's last weekday only. The costs fell, but the move before costs was a little below zero.
- `month-end-fix-move-fade` holds each pair against its own move after the fix. It earned 3.8 bp a month before costs (t = 1.8), and costs took 2.7 bp of it.

The revised unit failed on its side. Its write-up names the likely cause: "the month-end move takes its sign from the month's equity returns" (Melvin and Prins). A fixed side is then wrong in about half of the months. This revision keeps the pairs and the day. It changes two things:

- **The side comes from the month's equity returns,** as the source has it.
- **It holds one hour, the one that the source measures.** That is two fills a month in place of four, and none of the reversal after the fix.

**What was known before the test.** This thesis isn't blind to the data:

- `fx-month-end-equity-hedge` (another family, with two trials that this family's DSR doesn't count) takes nearly the same side on daily closes, and holds the whole last weekday. It was rejected, with −1.1 bp a month before costs (t = −0.38). Its write-up says that much of the move reverses inside that day, and asks for hourly bars through the fix. This unit is that test.
- Serfaty (2026, `docs/literature/costs-first-locked-rules.md`) tests a rule close to this one: GBPUSD over the month-end fix, with the sign of the S&P 500's month to date, from 2013 to 2026. It gives a profit factor of 2.15 and a t of 3.7 on 165 trades. The same rule on EURUSD gives a t of 0.45, and "always long on the last day earned most of the effect". So the pound's half of this test has a known favourable result, and the euro's has a known weak one.
- No result of this rule on these bars was seen.

## The mechanism

Fund managers who hedge foreign equities adjust their hedges at the London 4 p.m. fix on the month's last trading day, because their benchmarks are valued at that fix. A European or UK fund that holds US equities is short dollars forward. When its US equities rise, it must sell more dollars to stay hedged. A US fund that hedges its European equities must sell more euros and pounds when those equities rise. So the net order sells dollars when US equities beat foreign ones, and buys dollars when they lag.

The dealers know the orders before the fix and trade ahead of them, so the price moves in the hour before it. The hedgers lose: they trade at a known time, in a known direction, and accept the fix price whatever it is. A trader who takes the same side an hour earlier sells to them at the price that their own order made.

Reasons to expect less than the source finds:

- **The effect is small.** The source's coefficient is 14 bp for a 10% gap in equity returns. A usual month's gap is 2% to 3%, so the usual move is 3 to 4 bp, against about 2.7 bp for two fills.
- **The pattern is public** since 2015 at the latest, and the WM/R fix window was widened from one minute to five in 2015, to make such trades harder.

## The sources

- Melvin, M. and Prins, J. (2015). Equity hedging and exchange rates at the London 4 p.m. fix. *Journal of Financial Markets* 22: 50–72. The main source, as the write-ups of `fx-month-end-equity-hedge` and `month-end-fix-move-fade` quote it. It regresses the currency's return from 15:00 to 16:00 London time on the month's last day on the equity return "from the first to the second last day of the month", each country in its own currency and relative to ten countries. Its intraday data run from 2004-04-28 to 2012-12-31, so its sample end is 2012-12-31. It was published in 2015.
- Serfaty (2026), as above, from its page in `docs/literature/`.
- Krohn, Mueller and Whelan (2021), the family's first source.

This run read no external page (an unattended run, #1528). The remark on the wider fix window is from memory, not from a source read here.

## What the dependency graph says

Nothing that bears on the rule. The graph is built from daily closes, and section 4 of `docs/tickers/EURUSD.md` says that the latest build has no usable edge into `EURUSD`. `GBPUSD` has no report. The rule acts on one hour of one day a month and uses no edge. It neither agrees nor disagrees with one.

## The exact rule

- Tickers: `EURUSD` and `GBPUSD`, Dukascopy's hourly mid bars from 2003. `SPY` and `EFA` are read, not traded, from Alpha Vantage's hourly bars. `EFA` has no long hourly source yet, so this PR gives it one.
- Horizon: hourly.
- The US return: SPY's last close over its last close at the month's first bar of the pair, so its return for the month to the day before.
- The foreign return: the same for EFA, with EFA's price divided by the pair's. That puts EFA in euros for EURUSD and in pounds for GBPUSD. The source uses returns in each country's own currency, and EFA in dollars would hold the pair's own move of the month.
- Score: the US return less the foreign return. Above 0, the pair is held long (the hedgers sell dollars). Below 0, it is held short.
- When: the month's last weekday (`month_end(weekdays) <= $last`, `last: 1`), at 14:00 London time (`from: 14`, `to: 15`). The rule acts at 14:00, fills at 15:00, and closes at 16:00 (*When a rule acts*, `registry/README.md`). New York opens at 14:30 London time, or at 13:30 in the few weeks when the clocks differ, so the newest equity close is the day before's. That is the source's window.
- Sizing: `side: sign`, equal weights, half of the book in each pair. Bills at all other times.
- Benchmark: cash (three-month bills).
- Costs: each bar's quoted spread or 1 bp, whichever is wider, IBKR's spot-FX commission, and the pairs' carry (`fxcarry`).
- Parameters: `month: 1`, `last: 1`, `from: 14` and `to: 15` come from the source. None was tuned. There is no threshold on the size of the gap, because the source gives none.

## The result expected, and what refutes it

Expected: 1 to 4 bp a month before costs, against about 2.7 bp of costs. So the return is near that of bills. The rule holds a position for one hour a month, so a DSR of 0.95 over the family's five trials is unlikely. The most likely label is rejected.

Refuted: a mean return before costs on the hours held that isn't positive. That says that the hedgers' side, as SPY and EFA measure it, doesn't move the two pairs before the fix. A positive move that is smaller than the costs supports the mechanism and rejects the trade. A mean excess after 2012-12-31 that isn't above 0 says that the edge didn't last after the source.
