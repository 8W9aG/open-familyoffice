# Gold futures held across scheduled FOMC statements

Draw `draw-1210102334`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the eighth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Gold futures alone earn a premium as scheduled FOMC statements resolve.
- **Rule:** Hold GC from 13:00 to 16:00 ET around each scheduled FOMC statement, else bills.
- **Result:** Sharpe -0.89 and +1.0% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 4%; rejected.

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

## The result

The test: `scripts/backtest.py gold-fomc-statement --family`, on Yahoo's hourly continuous futures from 2024-07-11 to 2026-12-10 (13,823 periods), with idle cash at the three-month bill rate (`DTB3`), IBKR futures costs on the range estimate of the spread (#1175), and UK tax. The family's other seven units were run again with it, so that each record counts 8 trials. All seven stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.002 against the level 0.95, over 8 trials. StepM does not reject a zero alpha. The mean excess over cash after costs and tax is −0.000005 a period, so the excess check fails. The position check fails too: the mean gross exposure is 0.43%, 60 hours in 2.4 years. The look-ahead oracle and the tax check pass.

| Metric | This unit, net (trial 8) | `metals-fomc-statement`, net | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | +2.3% | −6.6% | +10.5% |
| A year | +1.0% | −2.8% | +4.2% |
| Volatility | 3.5% | 5.8% | 0.2% |
| Sharpe ratio | −0.89 | −1.17 | |
| Max drawdown | −4.2% | −11.2% | 0.0% |
| Mean gross exposure | 0.43% | 0.43% | |
| Costs, a share of capital | 2.4% | 3.2% | |

The `metals-fomc-statement` column is its record from this rerun, over the same span. It now includes the statement of 2026-12-09, so it differs a little from its own write-up.

**The thesis did not hold.** Its refutation was a mean excess over cash at or below zero after costs and tax. The excess is below zero. Gold lost less than the three-metal basket, and its costs were lower, as expected. But the costs were about 0.12% of capital a meeting, and gold lost more than that before costs. So the return before costs was below zero too, and costs are not the reason it fails.

**Each meeting.** Over the 20 statements, the mean return of the held hours with costs is −0.37% a meeting, with a standard deviation of 1.17% (`t = −1.43`). Only 8 of the 20 meetings made money. The worst meeting, 2026-06-17, lost 3.0%. On 2025-07-30, the day of the copper tariff news, gold lost 0.97%: a usual loss, not an outlier. So taking out copper and silver removed the tariff shock, but not the loss. Gold, too, fell in the statement's hours more often than it rose.

**After the source.** Brusa, Savor and Wilson was published on 2019-07-30, so the whole run is after the source. Over it the harness reports a Sharpe ratio of +0.29 before tax and a mean excess of −0.001% a period. The source tests stocks on the days around FOMC meetings, not gold in the hours of the statement. So this is not a test of its own claim.

**Which side of the case held.** The thesis named a case against it: gold as a hedge, which in the Ai and Bansal model earns a negative premium at the announcement. The sign of the result agrees with that case, but with `t = −1.43` over 20 meetings it does not show it. A short of gold across the statement would be fitted to this sample, and would be the family's ninth trial.

**What the family shows now.** Eight trials have held the metals before, across and after scheduled news. None passes. Held across the FOMC statement, the basket lost and gold alone lost less, but still lost. With 2.4 years of hourly bars, the family has no window left that a new trial could choose without the family's own data. A further trial needs a longer record.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars and 20 FOMC statements.
- **Quoted spreads for futures.** `GC` is on the range estimate (#1175). A spread estimated from the bar's range may not show the cost of a fill in the statement's hour.
- **Adjusted futures.** The returns include roll jumps (#464).

The dataset that would help most is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

None new. #1378 holds Brusa, Savor and Wilson (2020), and #1282 holds Ai and Bansal (2018).
