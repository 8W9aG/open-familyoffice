# The Canadian dollar follows crude's reaction to the weekly EIA report

## In brief

- **Claim:** The Canadian dollar follows crude oil's reaction to the weekly EIA report over the rest of the US afternoon.
- **Rule:** On each report day, hold CADUSD long or short by the sign of CL's four-hour move that spans the release, from 12:00 to 16:00 ET, else bills.
- **Result:** Return +3.7% a year against bills' +4.2% from 2024 to 2026, Sharpe -0.43, with a drawdown of 0.6%; rejected.

## The claim

On the day of EIA's Weekly Petroleum Status Report, the Canadian dollar keeps moving against the US dollar, in the hours after the release, in the direction of crude oil's reaction to the report. Oil reacts to the report in minutes. The rule bets that the currency of a large oil exporter takes hours to catch up.

## The mechanism

Oil is Canada's largest export, so a higher oil price raises Canada's export income and, other things equal, the Canadian dollar. The weekly report is news about oil, and it reaches the crude futures market first: the traders who watch the release trade CL. The FX desks that make prices in CADUSD watch many things, and a weekly oil number is a small part of them. If they adjust to the move in crude slowly, then after the release CADUSD has not yet moved as far as oil's move implies. A trader who holds CADUSD in the direction of oil's move earns the rest of the adjustment. The traders who lose are those who trade CADUSD at stale prices in those hours, such as hedgers and dealers who quote before they take in the oil move.

The case against it is strong. The link between oil and the Canadian dollar is loose at short horizons. FX is among the most liquid markets, and its algorithms read crude in real time. So any catch-up may be over within minutes, before the first bar that this rule can trade. `cad-oil-catch-up` found no catch-up over 21 days.

## The sources

- **The EIA reaction.** Ye and Karali (2016), as `crude-eia-report-drift-hourly` cites it, study crude's response to the weekly report. Neither this repo nor that unit gives a sample end, so none is given here. That unit and its fade, `crude-eia-report-fade-hourly`, found that CL does not keep moving, or reverse, from 12:00 to 16:00 ET. Both were rejected. This unit asks another question: not whether crude keeps moving, but whether the Canadian dollar follows the move that crude has already made.
- **Oil and the Canadian dollar.** Ferraro, Rogoff and Rossi (2015) are commonly cited for the link between oil and the Canadian dollar at a daily frequency. No review of them is in `docs/literature/` yet: #2585 asks for one. So this thesis rests on no number from them, and gives no sample end or publication date.
- **The rule is this unit's own.** No source gives it, so the spec sets no `source`, and the backtest has no after-the-source split. It was chosen in an unattended run, with no web search (#1528).

## The dependency graph

`docs/tickers/CADUSD.md` (data through 2026-12-11), section 4: the latest build has no usable edge into `CADUSD`. The draw's suggested edges, from the build as of 2020-01-01, go into `CHFUSD` and `JPYUSD` at daily and monthly lags, not into the Canadian dollar. So the rule uses no edge from the graph. The graph tests daily and monthly series, not hourly bars around an event, so it could not hold this edge.

## The rule

- **Tickers:** `CADUSD` (the Canadian dollar in US dollars), traded. `CL` (WTI front-month futures, Yahoo `CL=F`) is read only, through `reads`, and never held.
- **The days:** each Weekly Petroleum Status Report, from `macro-calendar`'s `wpsr.release`, known from 00:00 ET of the day before. It is usually on Wednesday at 10:30 ET.
- **The signal:** at each of the four hourly bars after the release (`hold: 4`), the sign of CL's return over the last four hourly bars (`window: 4`), read on CADUSD's bars. These four bars always hold the release, so the signal is crude's reaction to the report.
- **The position:** CADUSD long when crude rose, and short when it fell, with the whole book. Timing is copied from `crude-eia-report-drift-hourly`, so it holds from about 12:00 to 16:00 ET on a report day.
- **Otherwise:** three-month Treasury bills. The benchmark is cash (DTB3).
- **Costs:** CADUSD's registered spread of 2 bps from 2024, and its carry from the two short rates.

The parameters are copied from the crude unit and not tuned: four bars for the window and four for the holding.

## The result expected, and what refutes it

About two years of Yahoo's hourly bars give about 100 report days, and the rule trades about 400 hours. So the test has little power. If the thesis is right, the rule earns more than bills a year after spreads and carry, with a positive Sharpe over bills. The thesis is refuted if the rule's return is not above bills' after costs, or if the harness's verdict is `rejected`. A positive return that the harness can't tell from luck leaves the thesis unproven, not supported.

## The test

`uv run python scripts/backtest.py cad-follows-crude-eia-reaction`, on Yahoo's hourly bars from 2024-07-15 to 2026-12-15 (15,035 hours), with CADUSD's 2 bps spread and its carry. The rule held CADUSD on 128 report days, 494 hours, 3.3% of the time. As planned, the hours held were the four bars from 12:00 to 15:00 ET (the last ends at 16:00). A report on a holiday Thursday moved them later.

## The result

**Rejected.** From `backtests/cad-follows-crude-eia-reaction.json`:

- The rule earned +3.7% a year after costs, against bills' +4.2%. Its Sharpe over bills was -0.43, at a volatility of 1.2% a year, with a drawdown of 0.6%.
- In the hours it held CADUSD, its mean return was +0.0006% an hour, with a standard deviation of 0.0036%. Over 494 hours, that is a t-statistic of about 0.16. Random holdings of the same exposure beat it 75% of the time (null percentile 0.25, p = 0.75).
- The deflated Sharpe ratio was 0.25 against the level of 0.95, and StepM does not reject a zero alpha. The excess after costs is below zero.

**The thesis is refuted.** It earned less than bills after costs, and in the hours it held, its return was not different from zero. On these bars, nothing is left of crude's reaction for CADUSD to follow from noon on. That is the weak case foreseen in the thesis: if the Canadian dollar takes in the oil move at all, it does so before the first bar that the rule can trade. With no `source`, there is no after-the-source check.

## What it did without

- **A short sample.** Yahoo keeps about 730 days of hourly bars, so the test has about 120 report days and little power (#1360). The EIA archive of release times goes back to 2011.
- **Late entry.** Hourly bars start on the hour, so the first bar that the rule can trade after a 10:30 release starts at about 12:00 ET. Any catch-up in the first 90 minutes is out of reach.
- **Continuous futures as the signal.** CL is Yahoo's front-month series with ratio back-adjustment at rolls. A roll inside a report day's four bars would distort the signal. That is rare and does not change the verdict.
- **No surprise.** The analysts' consensus before each report is not free, so the rule reads crude's move, not the inventory surprise.

## Literature

The thesis cites two sources. Both already have open review issues: Ye and Karali (2016) in #1517, and Ferraro, Rogoff and Rossi (2015) in #2585. So this unit opens no new literature issue.
