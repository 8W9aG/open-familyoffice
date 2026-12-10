# Gold futures held across scheduled FOMC statements

Draw `draw-1210102334`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the eighth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-fomc-statement`

It held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) in equal shares from 13:00 to 16:00 ET around each scheduled FOMC statement. It was rejected: over 19 statements the three held hours lost 0.94% a meeting with costs (`t = −2.07`), and the return before costs was also below zero. The worst meeting, 2025-07-30, lost 7.6%, mostly because COMEX copper fell by about a fifth when refined copper was left out of the US copper tariff. That news is not the FOMC's. Without that meeting, the mean was still about −0.57% a meeting. Its write-up did not split the result by metal, so this revision does not know how gold alone did in those hours.

## The claim

Gold, held alone, earns a premium as scheduled FOMC statements resolve. Hold `GC` from one hour before each scheduled FOMC statement to two hours after it, and bills at all other times. Then the mean excess over cash after costs and UK tax is above zero.

## The mechanism

Ai and Bansal (2018) show that investors whose preferences are not expected utility pay a premium to hold an asset over the resolution of macroeconomic uncertainty, and that the premium is earned at the announcement. Brusa, Savor and Wilson (2020) find that the FOMC is the one central bank whose meetings carry such a premium. The FOMC moves the asset through US real rates and the dollar. Of the three metals, gold is priced most directly off those two: it has no yield and no industrial use of note. Copper and, in part, silver follow industrial demand and trade policy, which bring news of their own into the statement's hours, as the copper tariff did on 2025-07-30. So the equal-weight basket mixed the FOMC risk with other risk. If gold bears FOMC risk, the investor who holds it across the statement earns the premium, paid by those who cut exposure until the news is out.

There is a case against it. Gold is often a hedge, and in the Ai and Bansal model an asset that hedges announcement risk earns a negative premium at the announcement. This trial tests which of the two holds for gold in the statement's hours.

## The sources

- Brusa, F., Savor, P. and Wilson, M. (2020). One central bank to rule them all. *Review of Finance* 24(2), 263–304. It was published online on 2019-07-30. Its abstract, as read, states no sample end, so none is given. The backtest is split at the publication date, and the whole run is after it. #1378 holds its review. It tests stocks, not metals.
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4). #1282 holds its review.
- The family's seven runs. The choice of gold alone follows from `metals-fomc-statement`'s loss, which the copper tariff made worse. So this window and this ticker are not free of the family's data, and the DSR counts this unit as the family's eighth trial. `metals-pre-fomc-gold` held gold alone before the statement, not across it.

## What the dependency graph says

`yahoo-finance/GC=F` is a member of the graph (build of 2026-12-08), but no ticker report (`docs/tickers/GC.md`) exists, and the macro calendar is not a member. No edge of the graph tells when to hold gold in the hours of an FOMC statement. The thesis uses no edge of the graph, and the spec names none.

## The exact rule

- **Hold:** `GC` alone, long.
- **When:** `before(2) or after(1)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`, 14:00 ET). The rule acts at the start of each bar and holds the bar after it. So the decisions at 12:00, 13:00 and 14:00 ET hold the bars from 13:00 to 16:00 ET: the hour before the statement, the statement's hour, and the press conference's hour.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 2`, `lag_hours: 1`. These are `metals-fomc-statement`'s values, unchanged.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about 19 windows in Yahoo's 2.4 years of hourly bars; a positive mean return before costs in the held hours; costs below `metals-fomc-statement`'s 3.1% of capital, as `GC` has the narrowest spread of the three metals; and a positive mean excess over cash after costs and tax.

Refuted if the mean excess over cash after costs and tax is at or below zero, or if costs take more than a third of the Sharpe ratio before costs. With 19 events and eight trials in the family, a DSR at the level of 0.95 is unlikely even if the edge is real. So a positive excess with a low DSR is weak support, not proof.
