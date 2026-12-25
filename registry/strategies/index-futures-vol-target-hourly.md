# S&P 500 and Nasdaq-100 futures at a 12% volatility target, measured around the clock

Draw `draw-1225065904`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## In brief

- **Claim:** ES and NQ futures scaled each hour to a constant volatility, measured around the clock, earn a higher Sharpe ratio than the two held.
- **Rule:** Each hour, hold ES and NQ equally at the share that gives 12% volatility on 115 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.46 against buy and hold's +0.74 from 2024 to 2026, with a drawdown of 13% against 23%; rejected.

## The claim

A book of E-mini S&P 500 (ES) and Nasdaq-100 (NQ) futures, held in equal shares and scaled each hour to a constant volatility measured on its last week of round-the-clock hourly bars, earns a higher Sharpe ratio than the same two futures bought and held. It also has a smaller drawdown.

## Why this test

The hourly units on futures in the registry time the market by a signal: a clock, a weekday, an event, a gap, a trend, or a shock in another market. All of them are rejected, and costs decide many of them. None sizes a book by its own volatility, which trades little. The same rule on SPY (`spy-vol-target-hourly`), on SMH and on IWM with EEM is a candidate, but those funds trade only in the day session. `es-vol-target` scales ES on 60 daily bars, and is a candidate. So this unit applies the hourly rule to the market that trades through the night. It is not a revision of those units, because it holds other tickers, so it has no `family`.

## The mechanism

The leverage effect. Equity volatility rises after losses and stays high for days, and the expected return does not rise with it. A position scaled by the inverse of recent volatility is small in the turbulent spells after a fall, when each unit of risk pays least, and large in calm spells.

Why futures: a selloff that starts in Asian or European hours raises the volatility of ES and NQ before New York opens. A rule on SPY sees that night as one jump in its first bar. A rule on futures sees each hour of it, and can sell before the cash market opens.

Who loses to it: the holders who keep a constant exposure through a volatility spike, and the buyers that the scaled book sells to as volatility rises.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The Impact of Volatility Targeting", *The Journal of Portfolio Management* 45(1). Reviewed in [`docs/literature/impact-of-volatility-targeting.md`](../../docs/literature/impact-of-volatility-targeting.md). S&P 500 futures from 1988 to 2017 go from a Sharpe ratio of 0.50 unscaled to 0.59 scaled (Exhibit 8). Its data end in 2017 and it was published in 2018, so our whole sample is after it.
- **Against it:** Cederburg, O'Doherty, Wang and Yan (2020), reviewed in [`docs/literature/volatility-managed-portfolios-reply.md`](../../docs/literature/volatility-managed-portfolios-reply.md). It finds that the gain from volatility management mostly fails in real time.
- **The repo's own results:** `spy-vol-target-hourly`, which gives the target and the buffer, and whose write-up finds that most of its gain came from holding less, not from when it held less.

## What the dependency graph says

[`docs/tickers/NQ.md`](../../docs/tickers/NQ.md) (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into NQ. ES has no report. This rule uses no edge. The report also gives the autocorrelation of NQ's absolute daily returns, 0.277 at lag 1 and 0.315 at lag 5, so its volatility clusters strongly, as the rule needs. The rule does not come from the report's ideas.

## The exact rule

- Tickers: ES and NQ, Yahoo's continuous front-month futures, hourly bars, back-adjusted by the harness.
- Each hour, weight the two equally. Measure the book's volatility on its last 115 hourly bars, as a figure a year.
- Scale the book to a 12% volatility a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`).
- Parameters: `window: 115`, `target: 0.12`, `buffer: 0.25`. The target and the buffer are those of `spy-vol-target-hourly`. The window is the same five sessions, of 23 bars each. A whole number of sessions matters here: night hours are calmer than day hours, so another length would make the estimate move with the time of day. None is fitted, and no other value will be tried.
- Benchmark: the default, ES and NQ bought and held in equal shares.

Yahoo keeps about 730 days of hourly bars, so the test starts in 2024.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.1 above the benchmark's, a clearly smaller drawdown, and a lower mean return, because the mean exposure is below 1. The sample holds the selloff of April 2025, which should show the mechanism. About 2.4 years cannot tell a gain of 0.1 from zero, so a verdict of rejected is likely even if the claim is true.

Refuted if the Sharpe ratio after costs is at or below the benchmark's. The timing part of the claim is refuted if the return in the market is no better than that of random exposures with the same profile.

## The result

The test: `scripts/backtest.py index-futures-vol-target-hourly`, on Yahoo's hourly ES and NQ bars from 2024-07-19 to 2026-12-24 (13,986 periods). Idle cash earns the three-month bill rate.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.77 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The monthly Sharpe ratio over bills, after UK tax, is 0.11 below the benchmark's.

| Metric | Strategy, net | ES and NQ bought and held |
| --- | --- | --- |
| Total | +25.2% | +50.4% |
| A year | +9.7% | +18.3% |
| Volatility | 12.6% | 19.5% |
| Sharpe ratio | +0.46 | +0.74 |
| Sortino ratio | +0.64 | +1.07 |
| Max drawdown | −13.2% | −23.5% |

These figures are net of costs and before UK tax. The mean gross exposure was 75%. Costs came to 1.5% of capital, 5% of the Sharpe ratio before costs, so they did not decide the result.

**Did the thesis hold?** No. The Sharpe ratio is below the benchmark's, which the thesis named as its refutation. The drawdown is smaller, as expected, and the realised volatility is close to the target.

**The timing did not help.** A constant 75% share of the benchmark, with bills for the rest, keeps the benchmark's Sharpe ratio of about +0.75 over bills, before the cost of rebalancing it. So the shortfall comes from when the rule held less, not from holding less. The record's exposure null can't measure this. The rule is idle in one period only, so that null has only two possible values, and its p-value of 1.00 has no meaning (#4251). As a check after the test, 4,000 circular shifts of the rule's exposures against the benchmark's returns gave a mean Sharpe ratio of +0.73, with a standard deviation of 0.19. The rule, at +0.48 before costs, is at the 5th percentile. So its timing was worse than most random timing, in one sample of 2.4 years. That does not show that volatility targeting harms these futures in general.

**Note (2026-12-25, #4251):** The record's null now shifts the exposures circularly too, and it reads the mean excess return after costs. The rule is at the 3rd percentile (p = 0.97), which agrees with the check above. The pool-candidate check still fails and the verdict stays `rejected`.

**What happened in the turbulent months:**

| Month | Mean exposure | Strategy | ES and NQ held |
| --- | ---: | ---: | ---: |
| 2025-03 | 0.54 | −3.2% | −6.5% |
| 2025-04 | 0.35 | +0.3% | +1.8% |
| 2025-05 | 0.67 | +3.0% | +6.5% |
| 2025-11 | 0.70 | −2.1% | −0.9% |
| 2026-06 | 0.65 | −1.7% | −0.2% |
| 2026-11 | 0.49 | −3.2% | −3.6% |

The rule avoided half of the fall in March 2025. But it then held little through the rebounds of April and May. In November 2025 and June 2026 it lost more than the benchmark with less exposure. That fits selling after a fall and missing part of the recovery. In this sample the selloffs reversed within weeks, so the leverage effect that the thesis rests on did not pay.

**After the source.** The whole sample is after Harvey et al.'s sample end of 2017. The harness's split gives a Sharpe ratio of +0.79 against the benchmark's +0.95, before bills are taken off. So the source's edge on S&P 500 futures did not hold here.

## A harness bug, and the run before its fix

The first run of this spec tested a different rule by mistake. The harness counted 7 hourly bars a day, a US stock session, when it annualised the volatility of a future with 23 bars a day. So the 12% target acted like about 22%. That run held 91% on average, realised 16.5%, and gave a Sharpe ratio of +0.68 against +0.74. It was rejected too.

The fix (#4248) counts the bars of the series' own session, and it landed in its own PR (#4249). The spec and its parameters did not change between the two runs. The ledger counts one trial, because it identifies a trial by the spec. The result above is the run after the fix, which is the worse of the two.

## What it did without

- **A long sample.** Yahoo keeps about 730 days of hourly bars, so the test has one large selloff, that of spring 2025. The `wanted` entry asks for Databento's CME bars from 2010.
- **Quoted spreads.** ES and NQ pay a range estimate, which is likely too high (`docs/tickers/NQ.md`, section 3). The turnover is low, so this changes little.
- **Leverage.** The target is a cap, so the rule cannot hold more than 1 in calm spells, where Harvey et al.'s scaling earns part of its gain.

## Literature issues

None opened. Harvey et al. (2018) and Cederburg et al. (2020) are already reviewed in `docs/literature/`.
