# Metal futures held across FOMC statements when uncertainty is high

Draw `draw-1211021500`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the ninth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## What failed in `metals-fomc-statement`

It held COMEX gold (`GC`), silver (`SI`) and copper (`HG`) in equal shares from 13:00 to 16:00 ET around each scheduled FOMC statement. It was rejected: Sharpe −1.31 and −3.5% a year against bills' +4.2%. Over the 19 statements, the mean of the three held hours was −0.94% a meeting, and only 5 of the 19 made money. The return before costs was below zero, so costs were not the reason it failed. Its gold-only sibling, `gold-fomc-statement`, also made less than bills.

That rule held across every scheduled statement. But the theory that it rests on does not say that every statement pays a premium. It says that the premium is in proportion to the uncertainty that the news resolves. Most statements in 2024 to 2026 resolved little: the market had priced the decision. So the rule held the metals' noise and costs on calm meetings, where the theory expects no premium.

## The claim

The FOMC premium in the metals is paid only when the uncertainty before the statement is high. Hold `GC`, `SI` and `HG` across the statement, from 13:00 to 16:00 ET, only when the last known VIX close is above the mean of its last 20 closes. Their mean return in those hours is then positive after costs.

## The mechanism

Ai and Bansal (2018) show that, with risk preferences that are not expected utility, investors pay a premium to hold an asset over the resolution of macroeconomic uncertainty. The premium grows with the amount of uncertainty that the news resolves. Hu, Pan, Wang and Zhu (2022) add a second risk: the uncertainty about how much the news will move the market. They link the pre-announcement return to "the accumulation of heightened uncertainty and its later resolution", and they take the VIX as "a gauge of impact uncertainty". So when the VIX is above its recent level before a statement, more uncertainty waits to be resolved, and the premium for holding risk across the news should be larger. The investor who holds the metals then is paid by those who cut their exposure until the news is out. On a calm meeting there is little to resolve, and little to earn.

This differs from `metals-fomc-statement` in one change only: the VIX gate. The window, the tickers and the weights are the same, so the test isolates the gate.

## The sources

- Hu, G. X., Pan, J., Wang, J. and Zhu, H. (2022). Premium for heightened uncertainty: Explaining pre-announcement market returns. *Journal of Financial Economics* 145(3), 909–936. doi:10.1016/j.jfineco.2021.09.015. Its working paper is NBER w25817, which Crossref dates to May 2019. The abstract, as read, states no sample end, so none is given. The spec sets `published: 2019`, the year of the working paper, which the harness reads as 31 December 2019. That is later than the real date, so the split is not early. The whole run is after it. Crossref records no retraction. Its finding is for US stocks before nonfarm payrolls, ISM and GDP releases, and its abstract says the pattern is "similar to the pre-FOMC returns". It does not test metals, or the hours after the news. A literature issue is opened for it.
- Ai, H. and Bansal, R. (2018). Risk preferences and the macroeconomic announcement premium. *Econometrica* 86(4). #1282 holds its review.
- Brusa, F., Savor, P. and Wilson, M. (2020), as `metals-fomc-statement` cites it. #1378 holds its review.
- The family's eight runs. No run gated on uncertainty. The choice to gate the FOMC window follows from the earlier trials, so the DSR counts it as the family's ninth trial.

## What the dependency graph says

`yahoo-finance/GC=F`, `SI=F`, `HG=F` and `fred/VIXCLS` are members of the graph (build of 2026-12-08). No ticker report (`docs/tickers/GC.md`, `SI.md` or `HG.md`) exists, and the macro calendar is not a member. The graph's edges are daily and unconditional. No edge says when to hold the metals in the hours of an FOMC statement. The thesis uses no edge of the graph, and the spec names none.

## The exact rule

- **Hold:** `GC`, `SI` and `HG` in equal shares, long.
- **When:** both of these:
  - `before(2) or after(1)` on the scheduled FOMC statement (`macro-calendar`, `fomc.statement`, field `scheduled`, 14:00 ET), as in `metals-fomc-statement`. The decisions at 12:00, 13:00 and 14:00 ET hold the bars from 13:00 to 16:00 ET.
  - `series(fred.VIXCLS) > mean(series(fred.VIXCLS), 20)`: the last VIX close visible at the bar is above the mean of the last 20 VIX closes visible then. FRED posts the VIX on the business day after its date, and the store reads it from the end of that business day (#2297). So at 14:00 ET on a statement's day, the last known close is from two business days before.
- **Else:** three-month bills (`DTB3`).
- **Parameters:** `lead_hours: 2`, `lag_hours: 1`, `vix_window: 20`. The window of 20 closes is about one month, chosen before the test and not tuned.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: about half of the about 19 statements in Yahoo's 2.4 years of hourly bars pass the gate; a positive mean return before costs in the held hours of those meetings; and a positive mean excess over cash after costs and tax.

Refuted if the mean excess over cash after costs and tax is at or below zero. With about ten events and nine trials in the family, a DSR at the level of 0.95 is not possible even if the edge is real, and the position check will fail, as it did for `metals-fomc-statement`. So a positive excess would be weak support, not proof. The test is whether the gate changes the sign of the per-meeting mean.
