# The hour before the month-end London fix, on the equity hedgers' side

## In brief

- **Claim:** In the hour before the month-end London fix, the euro and the pound rise when US equities beat foreign ones over the month, and fall when they lag.
- **Rule:** On the month's last weekday, hold EURUSD and GBPUSD from 15:00 to 16:00 London time, long if SPY beat EFA over the month and short if not, else bills.
- **Result:** +1.2% a year against bills' +1.8% a year from 2003 to 2026, Sharpe -0.75, with a drawdown of 4.3%; rejected.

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

## The test

`uv run python scripts/backtest.py month-end-fix-equity-hedge-hour`, on Dukascopy's hourly `EURUSD` and `GBPUSD` mid bars from 2003-05-04 to 2026-12-28 (147,676 periods). Idle cash earned the three-month bill rate, a held pair earned or paid its carry, and a fill paid half of the bar's quoted spread or of 1 bp, whichever is wider, and IBKR's spot-FX commission. The unit was run once, and the rule did not change after the thesis. The record is `backtests/month-end-fix-equity-hedge-hour.json`.

`EFA` now has hourly bars from Alpha Vantage, 44,468 of them from 2001-08-27 to 2026-12-24. No day of `SPY`'s is missing, and the last close of a day is within 0.02% of Yahoo's at the median. The file was uploaded to the Volume at `observations/alpha-vantage-intraday/EFA@hourly.jsonl` on 2026-12-28 at 16:22 UTC.

## The result

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over the family's five trials. StepM doesn't reject a zero alpha.

| Metric | This revision, net | Bills |
| --- | --- | --- |
| Total | +33.5% | +52.6% |
| A year | +1.2% | +1.8% |
| Volatility | 0.8% | 0.1% |
| Sharpe ratio over bills | −0.75 | n/a |
| Max drawdown | −4.3% | 0.0% |
| Costs, share of capital | 5.6% | |

These figures are net of costs and before UK tax. The rule held a position for 283 hours, one on each month-end.

**The thesis is refuted.** It said that a mean return before costs that isn't positive refutes it. The record gives −4.7 bp a month over bills after costs, and costs are 2.0 bp of that. So the pairs moved about 2.7 bp a month against the rule. A separate check on the same bars, outside the harness, finds the same (282 month-ends from June 2003 to November 2026, before costs):

| Month-ends | EURUSD | GBPUSD | The book |
| --- | --- | --- | --- |
| All 282 | −3.6 bp (t = −2.5) | −2.0 bp (t = −1.1) | −2.8 bp (t = −2.1) |
| To 2012 (115) | −6.8 bp (t = −2.9) | −4.4 bp (t = −1.4) | −5.6 bp (t = −2.8) |
| After 2012 (167) | −1.4 bp (t = −0.8) | −0.3 bp (t = −0.1) | −0.8 bp (t = −0.5) |

- **The loss is largest inside the source's own sample.** So the failure isn't a pattern that decayed after it was published. The signal here doesn't measure what the source measures.
- **The size of the gap says nothing clear either.** The slope of the hour's return on the gap is −0.009 for EURUSD (t = −1.5) and +0.011 for GBPUSD (t = +1.8). The source's coefficient implies about +0.014.
- **Costs didn't decide it.** Two fills cost 2.0 bp, less than the 2.7 bp expected.

**After the source.** The mean excess over bills is below 0 on both sides of 2012-12-31, so the `after the source` check fails.

**The likely fault is the foreign leg.** The source compares each country with ten others. This rule subtracts EFA from SPY, and the two funds move together. Their gap is about 2% in a usual month, and a part of it comes from Japan's and Australasia's stocks, which have no part in a euro or pound hedge. This is a guess made after the test, and nothing here tests it.

### A lead found after the test

The same check also read the sign of SPY's month alone, which is close to Serfaty's rule:

| Side | EURUSD | GBPUSD |
| --- | --- | --- |
| The sign of SPY's month, all 282 | +3.6 bp (t = 2.5) | +8.6 bp (t = 5.1) |
| To 2012 (115) | +5.9 bp (t = 2.5) | +9.2 bp (t = 3.2) |
| After 2012 (167) | +1.9 bp (t = 1.1) | +8.1 bp (t = 4.1) |
| Always long, all 282 | −0.1 bp (t = −0.1) | +5.9 bp (t = 3.5) |

These are before costs, against 2.0 bp for two fills. It agrees with Serfaty on both points: the pound is strong and the euro weak, and being always long the pound earns most of the effect.

It is **not evidence for a trade yet**. It was seen on the full history, after this rule had failed, beside two other signals (the gap with EFA in dollars, and always long). A unit that trades it must join this family, count this look as hindsight, and set `source.sample_end` to 2026-12-28. Only month-ends after that date can test it. #4768 asks for it.

**The family.** It now counts five trials. The other four members were rerun as of their records' own times, and all stay rejected.

## What it had to do without

- **Each country's own equity index.** EFA is one fund for all developed markets outside North America. Dividing it by the pair puts it in the right currency for only a part of its stocks.
- **Dividends.** The rule reads the funds' prices. EFA pays twice a year and SPY four times, so in a payment month the gap is off by the payout.
- **Minutes.** Evans finds the largest moves from 15:45 to 16:00. An hourly bar can't separate them.
- **A holiday calendar.** `month_end(weekdays)` counts an exchange holiday as a weekday.
- **The newest EURUSD bars.** Dukascopy timed out when the run asked for them, so EURUSD ends with the cache's last bar, a few days before the end of the test. No month-end falls in those days.

## Datasets wanted

Daily total-market indices of the euro area and the UK, each in its own currency (in the YAML's `wanted`).

## Literature issues opened

None. The follow-up test of the lead is #4768. Issues #1857 (Melvin and Prins), #1858 (Evans) and #1740 (Krohn, Mueller and Whelan) already ask for their reviews, and Serfaty (2026) has its page.
