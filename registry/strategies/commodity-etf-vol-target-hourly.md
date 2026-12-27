## In brief

- **Claim:** GLD, SLV and USO scaled each hour to a constant volatility, measured on a week of hourly bars, earn a higher Sharpe ratio than the three held.
- **Rule:** Each hour, hold the three ETFs equally at the share that gives 12% volatility on 35 hourly bars, at most 1, kept within a 25% buffer, else bills.
- **Result:** Sharpe +0.25 against buy and hold's +0.30 from 2004 to 2026, with a drawdown of 56% against 59%; rejected.

## The claim

A book of GLD (gold), SLV (silver) and USO (front-month WTI crude oil futures), held in equal shares and scaled each hour to a constant volatility measured on its last week of hourly bars, earns a higher Sharpe ratio than the same three ETFs bought and held in equal shares. It also has a smaller drawdown.

## Why this test

The draw (`draw-1217024427`) is an explore draw for commodities at the hourly horizon. Its suggested tickers include USO and SLV. Every hourly commodity unit in the registry so far times the market by a signal: intraday momentum, shock reversal, the night, FOMC days, EIA reports, and lead-lag from another market. All of them are rejected. None of them sizes a commodity book by its own volatility. The same rule on SPY (`spy-vol-target-hourly`) and on IWM and EEM (`iwm-eem-vol-target-hourly`) is a candidate. On HYG (`hyg-vol-target-hourly`) it is rejected. So this unit applies that rule, unchanged, to the three commodity ETFs that have hourly bars back to 2006. It is not a revision of those units. It applies the same rule to other tickers, so it is a separate unit with no `family`.

## The mechanism

Equity volatility rises after losses, the leverage effect, and the expected return does not rise with it. A position that falls as volatility rises holds less in the spells when the return per unit of risk is low. Harvey et al. (2018) find that this raises the Sharpe ratio of equities and credit, but not of commodities. For commodities, they find that scaling cuts only the left tail and the volatility of volatility. So the main source predicts that this unit fails on the Sharpe ratio.

The case that it can still work rests on crude oil. Oil's largest losses came in spells of high volatility: the second half of 2008, late 2014 to early 2016, and March and April 2020, when USO lost most of its value. If oil's volatility rises after losses, as equity volatility does, then the scaled book holds less USO in those spells. A week of hourly bars sees such a spell within a day or two, earlier than the 20-day half-life of a daily estimate that Harvey et al. use. Gold works against the thesis: its volatility often rises when its price rises, so scaling cuts some of its gains.

The ones who lose are holders who keep the same exposure through turbulent spells and take the deeper losses.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *The Journal of Portfolio Management* 45(1). Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2018 is out of sample for it. For commodities, it finds no gain in the Sharpe ratio from scaling.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply by Cederburg et al., `docs/literature/volatility-managed-portfolios-reply.md`, for the same mechanism scaled by variance.
- **The repo's own results:** `spy-vol-target-hourly` and `iwm-eem-vol-target-hourly`, from which the window, target and buffer are taken unchanged.

## What the dependency graph says

`docs/tickers/GLD.md` (section 4, `data_through` 2026-12-10) says that the latest build has no usable edge into GLD. Its absolute daily returns are autocorrelated at 0.136, 0.170 and 0.142 at lags 1, 5 and 21, so its volatility clusters, but less than in equity funds. SLV and USO have no ticker report. The draw suggests the edge from EEM to SLV in the build as of 2020-01-01. `slv-follows-eem-hourly` tested it and is rejected. This rule uses no edge. It reads only each ETF's own past hourly prices.

## The exact rule

- Tickers: GLD, SLV and USO, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, weight the three ETFs equally. Measure the book's volatility on its last 35 hourly bars (five sessions), as a figure a year.
- Scale the book to a 12% volatility a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`), so the rule trades only when the volatility moves by more than that.
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all taken from `spy-vol-target-hourly`, none fitted here.
- Benchmark: 1/N of GLD, SLV and USO bought and held.
- Costs: the harness's model, with GLD's 1 bp and SLV's 2 bp quoted spreads, and the range estimate for USO, which has no quoted spread in the registry.

## The result expected, and what refutes it

Expected, from Harvey et al.: a Sharpe ratio within about 0.05 of 1/N's, and a drawdown well below 1/N's. The book's volatility is above 12% most of the time, so its mean exposure is below 1. If crude oil has a leverage effect at the hourly scale, the Sharpe ratio is above 1/N's.

The claim is refuted if the net Sharpe ratio is at or below 1/N's, or if the drawdown is not smaller. It is also refuted if the gain is gone in the span after 2018 (the after-the-source check). A higher Sharpe ratio that the deflated Sharpe ratio or StepM does not support is weak evidence, not a confirmation.

## The result

The harness ran the spec with `scripts/backtest.py commodity-etf-vol-target-hourly`, on 38,826 hourly bars from 2004-11-26 to 2026-12-16. The figures come from `backtests/commodity-etf-vol-target-hourly.json`.

| | This unit, after costs and before UK tax | The three bought and held | 1/N, reset each hour |
| --- | ---: | ---: | ---: |
| Return a year | +4.4% | +6.3% | +2.6% |
| Volatility a year | 13.2% | 21.9% | — |
| Sharpe ratio | +0.25 | +0.30 | +0.14 |
| Largest drawdown | 55.8% | 59.2% | 77.9% |

- The benchmark that the verdict reads is buy and hold. It buys each ETF at its listing with an equal share of the book, and then lets the shares drift. So it holds GLD alone until SLV and USO list, and its share in USO shrinks as USO loses. The unit resets to equal shares each hour, as 1/N does.
- Mean gross exposure is 70%, and the book is in the market on almost every bar. Costs total 23% of capital over 22 years and take 12% of the Sharpe ratio before costs. USO pays the range estimate, as it has no quoted spread in the registry.
- **Verdict label: rejected.** The deflated Sharpe ratio is 0.882 against the level 0.95, over 1 trial. StepM does not reject a zero alpha. The excess after costs and tax is below the benchmark's. The largest drawdown, 55.8%, is over the cap of 50%.
- **The timing adds nothing over a fixed share.** Against buy and hold scaled to the same mean exposure, its excess is −0.000035 a period. In the exposure null, random exposures with the same mean beat it every time (p = 1.000).
- **Factors.** Against the Fama–French five factors and momentum, its alpha is +0.022 ± 0.028, which is zero. Its market loading is 0.17.
- **After the source.** The split is at Harvey et al.'s sample end, 2017-12-31. Before it, the Sharpe ratio is +0.15 against the benchmark's +0.25 (23,062 periods). After it, it is +0.74 against +0.59 (15,764 periods), but its mean excess over the benchmark is still below zero (−0.002% a period), because it holds less of a book that rose.

**Did the thesis hold?** No. Over the whole span, the Sharpe ratio after costs is 0.05 below buy and hold's, and the drawdown is only 3 points smaller, still over the harness's cap. That is what Harvey et al. predict for commodities: no gain in the Sharpe ratio. The thesis's case for crude oil does not show. If USO's losses came in spells of high volatility, the scaled book would have avoided enough of them to beat a book that kept USO. It did not, before 2018 or over the whole span.

Two results are worth keeping. First, scaling beats 1/N reset each hour, with a Sharpe ratio of +0.25 against +0.14 and a drawdown of 56% against 78%. So against a book that keeps a third in USO, scaling helps. But buy and hold, which lets USO's share shrink as it loses, does better than both. Second, after 2018 the Sharpe ratio is above buy and hold's. That span holds gold's rise from 2024, and the exposure null says that a fixed lower share would do as well. It is not evidence of skill in the timing.

## What it had to do without

- **One book, not three.** The harness scales the whole book to its target, so GLD, SLV and USO are not scaled one by one. Harvey et al. scale each asset. So this test does not tell whether USO alone gains from scaling while gold loses.
- **No quoted spread for USO.** USO pays the range estimate from its hourly bars. The `wanted` entry asks for the issuer's quoted spread.
- **No source for gold's volatility.** The thesis says that gold's volatility often rises with its price. The run was unattended, so it read no source for this. Issue #3343 asks for a review of Baur (2012).
- **No SLV or USO report.** Neither has a `docs/tickers/` report, so the dependency graph's view of them was not read.
- **Alpha Vantage's hourly grid.** The regular session has seven bars a day, and the first one merges the open with the next half-hour.

## Literature issues opened

- Issue #3343, a review of Baur (2012), "Asymmetric volatility in the gold market", for the thesis's claim about gold.

Harvey et al. (2018), Moreira and Muir (2017) and the reply to Moreira and Muir already have pages in `docs/literature/`.

## Rerun with a registered spread (2026-12-27, #4485)

This strategy holds `USO`, which had no registered spread. So each fill paid an estimate from the bars' ranges, which is mostly volatility (`open_familyoffice/costs/spreads.py`). From 2024-01-01 it now pays 9.13 bp. The figure for `USO` is a stand-in, and probably too high, because no readable page states its spread. Before that date the estimate stays (`registry/README.md`, `spread`). Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +4.41% | +4.44% |
| Sharpe ratio, net | +0.250 | +0.252 |
| Maximum drawdown | -56.0% | -56.0% |
| Costs, of capital | 24.7% | 23.4% |
| Deflated Sharpe ratio | 0.807 | 0.810 |

The verdict does not change.
