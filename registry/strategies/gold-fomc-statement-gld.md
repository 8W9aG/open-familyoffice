# Gold held across scheduled FOMC statements, on 22 years of hourly fund bars

Draw `draw-1212010240`: a revise draw for `gold-fomc-statement` (hourly, futures). It is the tenth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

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
