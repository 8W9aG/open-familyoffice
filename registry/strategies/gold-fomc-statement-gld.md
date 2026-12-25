# Gold held across scheduled FOMC statements, on 22 years of hourly fund bars

Draw `draw-1212010240`: a revise draw for `gold-fomc-statement` (hourly, futures). It is the tenth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Gold earns a premium across scheduled FOMC statements, on a record eight times as long as the futures gave.
- **Rule:** Hold GLD from 13:30 ET to the close on each scheduled FOMC statement's day, else bills.
- **Result:** Sharpe +0.00 and +1.82% a year, against bills' +1.85% a year, from 2004 to 2026, with a drawdown of 10%; rejected.

## What failed in `gold-fomc-statement`

It held COMEX gold futures (`GC`) alone from 13:00 to 16:00 ET around each scheduled FOMC statement. It was rejected: over 20 statements the held hours lost 0.37% a meeting with costs (`t = −1.43`), and the return before costs was below zero too. Its write-up named the reason that no result in the family can be judged: Yahoo keeps about 730 days of hourly futures bars, so each trial sees about 20 statements. It closed with "a further trial needs a longer record". The draw's own note says the same of every futures ticker at the hourly horizon (#1360).

This revision changes the record, not the rule. It holds the SPDR Gold Shares fund (`GLD`), whose hourly bars come from Alpha Vantage (`alpha-vantage-intraday`) back to the fund's start in November 2004. That gives about 170 scheduled statements in place of 20. `GLD` holds bullion, so it tracks the same gold price as `GC` in the regular session, with no roll and a quoted spread of about 1 bp. So the draw's market changes from futures to the fund. The futures market can't answer the question at this horizon with the data the project has.

## The claim

Gold, held across scheduled FOMC statements, earns a premium. Hold `GLD` in the regular session's last hours on the day of each scheduled FOMC statement, across the statement and the press conference, and bills at all other times. Then the mean excess over cash after costs and UK tax is above zero, over 2004 to 2026.

## The mechanism

Ai and Bansal (2018) show that investors whose preferences are not expected utility pay a premium to hold an asset over the resolution of macroeconomic uncertainty, and that the premium is earned at the announcement. Brusa, Savor and Wilson (2020) find that the FOMC is the one central bank whose meetings carry such a premium. The FOMC moves gold through US real rates and the dollar. If gold bears FOMC risk, the investor who holds it across the statement earns the premium, paid by those who cut exposure until the news is out.

The case against it stays as in `gold-fomc-statement`: gold is often a hedge, and in the Ai and Bansal model an asset that hedges announcement risk earns a negative premium at the announcement. The short sample leaned to this side, but with `t = −1.43` it showed neither. A record eight times as long can tell the two apart.

## The sources

- Brusa, F., Savor, P. and Wilson, M. (2020). One central bank to rule them all. *Review of Finance* 24(2), 263–304. It was published online on 2019-07-30. Its abstract, as read, states no sample end, so none is given. The backtest is split at the publication date: about 15 years before it and 7 after it. #1378 holds its review. It tests stocks on the days of meetings, not gold in the statement's hours.
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4). #1282 holds its review.
- The family's nine runs. The 2024 to 2026 span of this run is the span that all nine trials saw, so it is not free of the family's data, and the DSR counts this unit as the family's tenth trial. The years from 2004 to mid-2024 are new to the family.

## What the dependency graph says

The GLD report (`docs/tickers/GLD.md`, `data_through: 2026-12-10`) says the latest build has no usable edge into `GLD`, and the macro calendar is not a member of the graph. No edge tells when to hold gold in the hours of an FOMC statement. The thesis uses no edge, and the spec names none.

## The exact rule

- **Hold:** `GLD` alone, long, on its Alpha Vantage hourly bars. Those bars are on Yahoo's grid, stamped at their start: 09:30, 10:30, and so on, to 15:30 to 16:00 ET.
- **When:** `before(2) or after(1)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`). The statement is at 14:15 ET to 2012 and at 14:00 from 2013. The rule acts at the start of each bar and holds the bar after it. So the decisions at 12:30, 13:30 and 14:30 ET are true, and the fund is held from 13:30 to the close at 16:00 ET: the statement and the press conference are inside that span. It holds no position overnight.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 2`, `lag_hours: 1`. These are `gold-fomc-statement`'s values, unchanged.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 170 scheduled statements from 2004-11 to 2026-12; a positive mean return a meeting before costs; costs of about 2 bp a meeting, far below `GC`'s 0.12%; and a positive mean excess over cash after costs and tax.

Refuted if the mean excess over cash after costs and tax is at or below zero. Also refuted if the mean return a meeting is above zero only before 2019-07-30 and not after it, since the source would then explain what came before it but not what came after. With about 170 meetings, a t-statistic below 2 on the mean a meeting means no reliable premium. The position check will likely fail, because the fund is held about 2.5 hours in 8 sessions a year. That alone does not refute the claim, but it keeps the verdict at rejected.

## The result

The test: `scripts/backtest.py gold-fomc-statement-gld --family`, on `GLD`'s hourly bars from Alpha Vantage from 2004-11-18 to 2026-12-10 (38,817 periods), with idle cash at the three-month bill rate (`DTB3`), the issuer's 1 bp spread from 2024 and the range estimate before it, and UK tax. The family's other nine units were run again with it, so that each record counts 10 trials. All nine stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.000 against the level 0.95, over 10 trials. StepM does not reject a zero alpha. The mean excess over cash after costs and tax is +0.000001 a period, so the excess check passes, but only just. The position check passes too, against what the thesis expected: the mean gross exposure is 1.36%, at the least of 1%. The look-ahead oracle and the tax check pass. The unit is not a pool candidate: over its 528 held hours the null p-value is 0.50.

| Metric | This unit, net (trial 10) | Cash (`DTB3`) |
| --- | --- | --- |
| Total | +53.2% | +49.7% |
| A year | +1.95% | +1.84% |
| Volatility | 2.6% | 0.2% |
| Sharpe ratio | +0.05 | |
| Max drawdown | −9.3% | 0.0% |
| Mean gross exposure | 1.36% | |
| Costs, a share of capital | 19.2% | |

**Each meeting.** The rule held the fund on 176 scheduled statement days: the bars that start at 13:30, 14:30 and 15:30 ET, to the close at 16:00. In the record, each meeting also has one entry on the next day's first bar. All 176 of those entries are below zero and small (mean −0.047%). So they are the cost of the exit, booked on the next bar, and not a position held overnight. With those costs, the mean excess over cash is +0.019% a meeting, with a standard deviation of 1.06% (`t = 0.24`). 88 of the 176 meetings made money. The costs were about 0.11% a meeting (19.2% of capital over 176 meetings), so the mean before costs was about +0.13% a meeting.

| Span | Meetings | Mean a meeting, net | `t` | Meetings that made money |
| --- | --- | --- | --- | --- |
| All, 2004 to 2026 | 176 | +0.019% | 0.24 | 88 |
| Before the source (to 2019-07-29) | 117 | +0.018% | 0.17 | 54 |
| After the source (from 2019-07-30) | 59 | +0.021% | 0.17 | 34 |
| Before `gold-fomc-statement`'s span (to 2024-07-10) | 156 | +0.055% | 0.65 | 79 |
| `gold-fomc-statement`'s span (from 2024-07-11) | 20 | −0.262% | −1.01 | 9 |

The best meeting, 2009-03-18, gained 6.3%: the FOMC said it would buy long Treasuries. Without it, the mean is −0.017% a meeting. The worst, 2026-06-17, lost 2.9%. It was also the worst meeting for `GC` in `gold-fomc-statement`.

**The thesis did not hold.** In sign it was not refuted: the mean excess after costs and tax is above zero, and the mean a meeting is above zero both before and after the source. But the thesis said that with about 170 meetings a `t` below 2 means no reliable premium, and `t` is 0.24. One meeting, 2009-03-18, makes the whole mean. The excess over cash is about 0.1% a year, at a volatility of 2.6%.

**After the source.** Brusa, Savor and Wilson was published on 2019-07-30. The harness splits the run there. Before the split, the Sharpe ratio before tax is +0.56 over 25,854 periods; after it, +1.13 over 12,963 periods. Both are below those of bills over the same spans, and the mean excess is +0.0000007 and +0.0000009 a period. So the after-the-source span is no worse than the span before it, but neither shows a premium. The source tests stocks on meeting days, not gold in the statement's hours.

**What the longer record shows about the short one.** On the 20 meetings that `GC` covered, `GLD` lost 0.26% a meeting (`t = −1.01`), near `GC`'s −0.37%. Before that span, over 156 meetings, it made +0.055% a meeting (`t = 0.65`). So the loss that the futures saw belonged to the last two years, not to gold across FOMC statements. Neither the premium of Ai and Bansal nor the hedge's negative premium shows in gold in the statement's hours. Gold's mean move there is near zero, and its spread is wide.

**What the family shows now.** Ten trials have held the metals before, across and after scheduled news. None passes. This is the first with a long record, and it finds no premium across the FOMC statement in gold. A short of gold across the statement would lose to costs: the mean before costs is about +0.13% a meeting, above zero.

## What it did without

- **The futures themselves.** `GLD` stands for `GC`. It trades only in the regular session, so it can't hold the hours of a statement outside the session, and it has the fund's fee of 0.40% a year. Its spread before 2024 is the range estimate, which may overstate the cost of a fill at the close.
- **The 30-minute grid of the statement.** The bars start at 13:30, so the statement at 14:00 falls inside the bar that starts at 13:30. The rule can't hold from exactly 13:00.

The dataset that would make it a test of the futures is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

None new. #1378 holds Brusa, Savor and Wilson (2020), and #1282 holds Ai and Bansal (2018).
