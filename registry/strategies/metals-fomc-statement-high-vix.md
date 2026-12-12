# Metal futures held across FOMC statements when uncertainty is high

Draw `draw-1211021500`: a revise draw for `metals-fomc-statement` (hourly, futures). It is the ninth trial in the family `metals-macro-announcement`, and the earlier units stay published unchanged. This thesis was written before any test.

## In brief

- **Claim:** Metal futures earn a premium across FOMC statements when the VIX shows high uncertainty before them.
- **Rule:** Hold GC, SI and HG from 13:00 to 16:00 ET around each scheduled FOMC statement when the VIX is above its 20-day mean, else bills.
- **Result:** Sharpe -0.61 and +2.3% a year, against bills' +4.2% a year, from 2024 to 2026, with a drawdown of 3%; rejected.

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

## The result

The test: `scripts/backtest.py metals-fomc-statement-high-vix --family`, on Yahoo's hourly continuous futures from 2024-07-11 to 2026-12-11 (13,843 periods), with idle cash at the three-month bill rate (`DTB3`), IBKR futures costs on the range estimate of the spread (#1175), and UK tax. The family's other eight units were run again with it, so that each record counts 9 trials. All eight stay rejected.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.008 against the level 0.95, over 9 trials. StepM does not reject a zero alpha. The mean excess over cash after costs and tax is −0.000003 a period, so the excess check fails. The position check fails too: the mean gross exposure is 0.24%, 33 hours in 2.4 years. The look-ahead oracle and the tax check pass. Costs take 24% of the Sharpe ratio before costs, inside Carver's limit of a third.

| Metric | This unit, net (trial 9) | `metals-fomc-statement`, net (rerun) | Cash (`DTB3`) |
| --- | --- | --- | --- |
| Total | +5.7% | −6.5% | +10.5% |
| A year | +2.3% | −2.8% | +4.2% |
| Volatility | 2.9% | 5.8% | 0.2% |
| Sharpe ratio | −0.61 | −1.17 | |
| Max drawdown | −3.3% | −11.2% | 0.0% |
| Mean gross exposure | 0.24% | 0.43% | |
| Costs, a share of capital | 1.8% | 3.2% | |

**The thesis did not hold.** Its refutation was a mean excess over cash at or below zero after costs and tax. The excess is below zero. The unit loses less than `metals-fomc-statement` because it holds the metals at fewer meetings, not because the meetings that it holds pay a premium.

**Each meeting.** The run now has 20 scheduled statements, one more than `metals-fomc-statement`'s first run. The gate was open at 11 of them. The three held hours of those 11 made a mean of −0.39% a meeting with costs, with a standard deviation of 1.06% (`t ≈ −1.2`), and 4 of the 11 made money. The 9 meetings that the gate closed made a mean of −1.33%. Most of that difference is one meeting: 2025-07-30, −7.5%, the day that COMEX copper fell when refined copper was left out of the US copper tariff. The gate was closed then. Without that meeting, the closed meetings' mean is about −0.56%, close to the open meetings' −0.39%. So the VIX gate did not separate meetings that pay from meetings that do not. It avoided one large loss whose cause was not the FOMC.

**After the source.** Hu, Pan, Wang and Zhu's working paper is dated 2019, so the whole run is after the source. Over it, the harness reports a mean excess of −0.0003% a period. The source tests US stocks overnight before nonfarm payrolls, ISM and GDP releases, not metals in the hours of an FOMC statement. So this is not a test of its own claim. In this sample, a high VIX before a statement did not make holding the metals across it pay.

**What the family shows now.** Nine trials have held the metals before, across and after scheduled news, with and without a gate. Only the windows before FOMC statements (`metals-pre-fomc`, `metals-pre-fomc-gold`) made more than bills, and none passes. Held across the statement, the metals lose with the gate and without it. The family's 2.4 years of hourly bars, with 20 statements, can't tell a small premium from noise. A further trial needs a longer record, such as `databento-cme-globex`.

## What it did without

- **A long intraday record.** About 2.4 years of hourly bars and 20 FOMC statements, of which the gate kept 11.
- **A VIX on the day.** FRED posts the VIX a business day late, so at a statement the gate reads the close from two business days before. An intraday VIX, or the VIX's own futures, would read the uncertainty of the morning of the statement.
- **Quoted spreads for futures.** `GC`, `SI` and `HG` are on the range estimate (#1175).
- **Adjusted futures.** The returns include roll jumps (#464).
- **News other than the FOMC.** The rule can't leave out a day when other news, such as the copper tariff on 2025-07-30, falls in the same hours. Here the gate left that day out by chance.

The dataset that would help most is multi-year hourly COMEX bars with quoted spreads (`databento-cme-globex`), under `wanted` in the YAML.

## Literature issues opened

Issue #2633 is for Hu, Pan, Wang and Zhu (2022). #1282 holds Ai and Bansal (2018), and #1378 Brusa, Savor and Wilson (2020).
